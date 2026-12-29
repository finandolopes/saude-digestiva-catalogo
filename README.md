# Catálogo de produtos do Saúde Digestiva

Gera, de graça e na nuvem do GitHub, o arquivo que o app baixa em **Produtos e rótulos › Baixar catálogo**.

## Configurar (uma vez, dá para fazer pelo navegador)
1. Crie um repositório **público** no GitHub chamado `saude-digestiva-catalogo`. Público é necessário para o app baixar sem senha. Não coloque o código do app aqui.
2. Envie `build_products.py` e este `README.md`.
3. Em *Add file › Create new file*, digite o nome `.github/workflows/catalogo.yml` e cole o conteúdo do arquivo de mesmo nome.
4. Abra *Actions › Atualizar catálogo › Run workflow* e espere o ✅.
5. Confira em *Releases › catalogo* se há um `.db.gz` e um `products_br.json`.
6. Confira no app o endereço em `lib/core/constants.dart`:
   ```dart
   static const catalogBase = 'https://github.com/finandolopes/saude-digestiva-catalogo/releases/download/catalogo';
   ```

O app já vem apontando para `finandolopes`. Se mudar de usuário ou de nome de repositório, atualize essa linha.

## Atualização
Roda sozinho todo dia 3. O GitHub desliga agendamentos de repositórios públicos sem atividade por 60 dias: se isso acontecer, reative em *Actions* ou clique em *Run workflow*. O app continua usando o último catálogo publicado.

## Licença dos dados
Contém informações do [Open Food Facts](https://world.openfoodfacts.org), disponíveis sob a [Open Database License (ODbL)](https://opendatacommons.org/licenses/odbl/1-0/). O catálogo gerado segue a mesma licença.
