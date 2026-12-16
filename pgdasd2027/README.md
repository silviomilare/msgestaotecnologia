# pgdasd2027 — cliente da API PGDAS-D 2027 (Receita Integra)

Cliente Python (só biblioteca padrão) para os 3 serviços da primeira entrega, prevista para jan/2027
(PA >= 202701). Documentação oficial (**em construção**, revisar antes de produção):
https://docs-integrarfb.estaleiro.serpro.gov.br/servicos/simples-nacional/pgdasd2027/

| Método | Endpoint (`https://api.receitafederal.gov.br/pgdasd2027/v1`) | idServico |
|---|---|---|
| `consultar_declaracao_recibo` | `/consultar-declaracao-recibo` | `CONSDECREC13` |
| `entregar_declaracao` | `/entregar-declaracao` | `TRANSDECLARACAO11` |
| `gerar_das` | `/gerar-das` | `GERARDAS12` |

## Uso
```python
from pgdasd2027 import PgdasdClient
c = PgdasdClient()   # lê PGDASD2027_TOKEN e PGDASD2027_AUTOR (CPF/CNPJ do titular da credencial)
r = c.gerar_das("11222333000181", 202701, "20270331")
```
`entregar_declaracao` **simula por padrão** (`transmitir=False`): devolve os valores devidos sem transmitir.
Não há retry automático nele (um 504 pode ter transmitido; consulte antes de reenviar — a nova entrega deve ser retificadora).

## Segurança / LGPD
- Token só por variável de ambiente; nunca em código, log ou repositório. Não aparece em `repr` nem em erros.
- Respostas trazem PDFs e dados fiscais do contribuinte: não logar o corpo; armazenar com controle de acesso.
- O autor do pedido deve ser o titular da credencial; se diferente do contribuinte, a RFB valida a procuração eletrônica (e-CAC).
- Esta pasta fica dentro do site público: `.py`/`.md` já são bloqueados pelo nginx; `data/*.json` (de-para público da Receita) é servido.

## De-para de atividades
`depara.antiga_para_nova("4")` → `["1", "3"]` (escolha conforme a operação); lista vazia = sem correspondência direta.
Dados em `data/de_para_atividades.json` (fonte: Documentação de Apoio ao PGDAS-D 2027 v2, RFB, dez/2026).

## Testes
`python3 -I pgdasd2027/tests/test_pgdasd2027.py`
