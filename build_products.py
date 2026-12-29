#!/usr/bin/env python3
"""Gera o catálogo de produtos vendidos no Brasil usado pelo leitor de código de barras.

Fonte: Open Food Facts (https://world.openfoodfacts.org), licença ODbL 1.0.
A base gerada também fica sob ODbL: mantenha o crédito e deixe o arquivo público.

Uso:
  python3 build_products.py                 # baixa (mais de 1 GB) e gera dist/ para publicar
  python3 build_products.py arquivo.csv.gz  # usa um arquivo já baixado
  python3 build_products.py --embed         # põe dentro do app o catálogo já publicado (2 MB)
"""
import csv
import datetime
import gzip
import hashlib
import io
import json
import os
import re
import shutil
import sqlite3
import sys
import urllib.request

URL = "https://static.openfoodfacts.org/data/en.openfoodfacts.org.products.csv.gz"
HERE = os.path.dirname(os.path.abspath(__file__))
EMBED = os.path.join(os.path.dirname(HERE), "assets/products")
PUBLISHED = "https://github.com/finandolopes/saude-digestiva-catalogo/releases/download/catalogo/"
DIST = os.path.join(HERE, "dist")
# Menos que isso indica arquivo de origem quebrado: melhor manter o catálogo anterior no ar.
MIN_PRODUCTS = int(os.environ.get("MIN_PRODUCTS", "1000"))
AGENT = "SaudeDigestiva-catalogo/1.0"


def clean(s, n):
    return re.sub(r"\s+", " ", s or "").strip()[:n]


def tags(s):
    """'en:milk,en:gluten' -> 'milk, gluten'"""
    return ", ".join(t.split(":")[-1].replace("-", " ") for t in (s or "").split(",") if t)


def rows(stream):
    csv.field_size_limit(1 << 27)
    for r in csv.DictReader(stream, delimiter="\t", quoting=csv.QUOTE_NONE):
        if "en:brazil" not in (r.get("countries_tags") or "").split(","):
            continue
        code = re.sub(r"\D", "", r.get("code") or "")
        name = clean(r.get("product_name") or r.get("generic_name"), 120)
        # Códigos 2xx são internos de loja: o mesmo número é produto diferente em cada mercado.
        if len(code) not in (8, 12, 13, 14) or not name or (len(code) == 13 and code[0] == "2"):
            continue
        ingredients = clean(r.get("ingredients_text"), 2000)
        allergens = tags(r.get("allergens"))
        if allergens:
            ingredients = f"{ingredients.rstrip('.')}. Contém: {allergens}." if ingredients else f"Contém: {allergens}."
        yield (code.lstrip("0"), name, clean((r.get("brands") or "").split(",")[0], 60), clean(r.get("quantity"), 30),
               ingredients, tags(r.get("traces_tags") or r.get("traces")))


def build(source, out):
    os.makedirs(os.path.dirname(out), exist_ok=True)
    tmp = out + ".tmp"
    if os.path.exists(tmp):
        os.remove(tmp)
    db = sqlite3.connect(tmp)
    db.execute("CREATE TABLE products(code TEXT PRIMARY KEY, name TEXT NOT NULL, brand TEXT, quantity TEXT, "
               "ingredients TEXT, traces TEXT) WITHOUT ROWID")
    for n, row in enumerate(source, 1):
        db.execute("INSERT OR REPLACE INTO products VALUES(?,?,?,?,?,?)", row)
        if n % 5000 == 0:
            print(f"{n} produtos…", flush=True)
    db.commit()
    total = db.execute("SELECT COUNT(*) FROM products").fetchone()[0]
    db.execute("VACUUM")
    db.close()
    os.replace(tmp, out)
    print(f"{total} produtos em {out} ({os.path.getsize(out) / 1e6:.1f} MB)")
    return total


def publish(source):
    """Gera dist/products_br-AAAAMMDD.db.gz e dist/products_br.json, que o app lê antes de baixar."""
    shutil.rmtree(DIST, ignore_errors=True)
    db = os.path.join(DIST, "products_br.db")
    total = build(source, db)
    if total < MIN_PRODUCTS:
        sys.exit(f"Só {total} produtos (mínimo {MIN_PRODUCTS}). Nada foi publicado.")
    today = datetime.datetime.now(datetime.timezone.utc).date()
    name = f"products_br-{today:%Y%m%d}.db.gz"
    gz = os.path.join(DIST, name)
    with open(db, "rb") as i, gzip.open(gz, "wb", 9) as o:
        shutil.copyfileobj(i, o)
    with open(gz, "rb") as f:
        sha = hashlib.file_digest(f, "sha256").hexdigest()
    info = {"schema": 1, "file": name, "date": today.isoformat(), "count": total, "bytes": os.path.getsize(gz),
            "dbBytes": os.path.getsize(db), "sha256": sha, "source": "Open Food Facts", "license": "ODbL-1.0"}
    os.remove(db)
    with open(os.path.join(DIST, "products_br.json"), "w", encoding="utf-8") as f:
        json.dump(info, f, indent=2)
    print(json.dumps(info, indent=2))


def fetch(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": AGENT})) as r:
        return r.read()


def embed():
    text = fetch(PUBLISHED + "products_br.json")
    info = json.loads(text)
    gz = fetch(PUBLISHED + info["file"])
    if hashlib.sha256(gz).hexdigest() != info["sha256"]:
        sys.exit("O arquivo baixado não confere. Tente de novo.")
    os.makedirs(EMBED, exist_ok=True)
    with open(os.path.join(EMBED, "products_br.db"), "wb") as f:
        f.write(gzip.decompress(gz))
    with open(os.path.join(EMBED, "products_br.json"), "wb") as f:
        f.write(text)
    print(f"Catálogo de {info['date']} com {info['count']} produtos em {EMBED}")


def main():
    args = sys.argv[1:]
    if args == ["--embed"]:
        return embed()
    if args:
        raw = open(args[0], "rb")
    else:
        print("Baixando o Open Food Facts; pode demorar bastante…")
        raw = urllib.request.urlopen(urllib.request.Request(URL, headers={"User-Agent": AGENT}))
    with raw:
        data = raw if args and not args[0].endswith(".gz") else gzip.GzipFile(fileobj=raw)
        publish(rows(io.TextIOWrapper(data, encoding="utf-8", errors="replace", newline="")))


if __name__ == "__main__":
    main()
