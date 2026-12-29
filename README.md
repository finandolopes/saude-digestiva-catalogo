# Catálogo de produtos do Saúde Digestiva

Gera, de graça e na nuvem do GitHub, o arquivo que o app baixa em **Produtos e rótulos › Procurar atualização**.

## Como funciona
O workflow *Atualizar catálogo* baixa a base do Open Food Facts, separa os produtos vendidos no Brasil e publica em *Releases › catalogo* um `.db.gz` e um `products_br.json`. O app lê os dois pelo endereço em `lib/core/constants.dart` (`catalogBase`). O repositório precisa continuar público e com este nome.

Para colocar o catálogo mais novo dentro do app antes de uma versão da loja, rode no projeto: `python3 catalogo/build_products.py --embed`.

## Atualização
Roda sozinho todo dia 3. O GitHub desliga agendamentos de repositórios públicos sem atividade por 60 dias: se isso acontecer, reative em *Actions* ou clique em *Run workflow*. O app continua usando o último catálogo publicado.

## Licença dos dados
Contém informações do [Open Food Facts](https://world.openfoodfacts.org), disponíveis sob a [Open Database License (ODbL)](https://opendatacommons.org/licenses/odbl/1-0/). O catálogo gerado segue a mesma licença.
