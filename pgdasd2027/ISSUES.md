# Issues propostas — PGDAS-D 2027

Rascunhos prontos para abrir no GitHub (a sessão não conseguiu criá-las: 403).

## PGDAS-D 2027: credenciais Receita Integra e procuração e-CAC

Obter e configurar o acesso à API.
- [ ] Contratar/habilitar o Receita Integra e gerar credenciais (página "Gerando credenciais" da documentação).
- [ ] Definir o titular da credencial (`autorPedidoDados`): ele deve ser o dono do token.
- [ ] Para clientes: outorga de procuração eletrônica no e-CAC à MS Gestão (se autor != contribuinte a RFB valida a procuração; 403 se ausente).
- [ ] Guardar token apenas em variável de ambiente/cofre (`PGDASD2027_TOKEN`, `PGDASD2027_AUTOR`); nunca em repositório, log ou exemplo.
- [ ] Só contribuinte tipo 2 (PJ) é aceito.

Documentação oficial (em construção, revisar antes de produção): https://docs-integrarfb.estaleiro.serpro.gov.br/servicos/simples-nacional/pgdasd2027/

Prazo: uso da API a partir de 01/02/2027, para o PA 01/2027. Cliente base: `pgdasd2027/` (commit local `fd871b2`, branch `claude/receita-federal-codigo-sistema-plssli`).

## PGDAS-D 2027: integrar o cliente `pgdasd2027` ao sistema

Ligar o cliente Python (`pgdasd2027/`, stdlib) ao sistema da MS Gestão.
- [ ] Confirmar repositório e stack do sistema (hoje este repositório é só o site).
- [ ] Expor consultar / entregar / gerar DAS como serviço interno.
- [ ] Configuração por ambiente (base URL, token, autor); timeouts.
- [ ] Teste contra o ambiente real quando houver credenciais (os testes atuais usam transporte simulado).

Documentação oficial (em construção, revisar antes de produção): https://docs-integrarfb.estaleiro.serpro.gov.br/servicos/simples-nacional/pgdasd2027/

Prazo: uso da API a partir de 01/02/2027, para o PA 01/2027. Cliente base: `pgdasd2027/` (commit local `fd871b2`, branch `claude/receita-federal-codigo-sistema-plssli`).

## PGDAS-D 2027: migrar atividades (43 -> 14) com de-para

A partir de 2027 as atividades passam de 43 para 14. Dados em `pgdasd2027/data/de_para_atividades.json` (fonte: Documentação de Apoio v2, RFB).
- [ ] Mapear o cadastro de atividades dos clientes (até 2026) para a nova lista via `depara.antiga_para_nova()`.
- [ ] Casos ambíguos ("1 ou 3", etc.) e sem correspondência direta exigem decisão manual: tela de revisão.
- [ ] Respeitar a tabela de compatibilidade (tributo x situação) do ZIP de apoio.
- [ ] CBS (333333) e IBS (2756) passam a compor a apuração.

Documentação oficial (em construção, revisar antes de produção): https://docs-integrarfb.estaleiro.serpro.gov.br/servicos/simples-nacional/pgdasd2027/

Prazo: uso da API a partir de 01/02/2027, para o PA 01/2027. Cliente base: `pgdasd2027/` (commit local `fd871b2`, branch `claude/receita-federal-codigo-sistema-plssli`).

## PGDAS-D 2027: simulação da entrega e comparação de valores

`TRANSDECLARACAO11` com `indicadorTransmissao=false` devolve os valores devidos sem transmitir.
- [ ] Tela/rotina de simulação antes de transmitir (padrão do cliente já é simular).
- [ ] `indicadorComparacao=true`: `valoresParaComparacao` precisa ser IDÊNTICO ao calculado (0,01 de diferença bloqueia).
- [ ] Mostrar valores por tributo (IRPJ, CSLL, CPP, ICMS, ISS, CBS, IBS).

Documentação oficial (em construção, revisar antes de produção): https://docs-integrarfb.estaleiro.serpro.gov.br/servicos/simples-nacional/pgdasd2027/

Prazo: uso da API a partir de 01/02/2027, para o PA 01/2027. Cliente base: `pgdasd2027/` (commit local `fd871b2`, branch `claude/receita-federal-codigo-sistema-plssli`).

## PGDAS-D 2027: entrega e retificação de declaração

- [ ] Transmissão original (`tipoDeclaracao=1`) e retificadora (`2`).
- [ ] Se já houve transmissão (inclusive pela web, segundos antes), a entrega deve ser retificadora: consultar antes de enviar.
- [ ] Sem retry automático (504 pode ter transmitido).
- [ ] Regras: primeiro PA como optante exige `folhasSalario` anteriores + do PA e `receitasBrutasAnteriores`; a partir do 2º PA só a folha do próprio PA e nenhuma receita anterior.
- [ ] Qualquer erro => nada é salvo.

Documentação oficial (em construção, revisar antes de produção): https://docs-integrarfb.estaleiro.serpro.gov.br/servicos/simples-nacional/pgdasd2027/

Prazo: uso da API a partir de 01/02/2027, para o PA 01/2027. Cliente base: `pgdasd2027/` (commit local `fd871b2`, branch `claude/receita-federal-codigo-sistema-plssli`).

## PGDAS-D 2027: guardar recibo, declaração e DAS (PDF) com LGPD

Respostas trazem PDFs em base64 (recibo, declaração, DAS, notificação/DARF da MAED).
- [ ] Armazenar com controle de acesso, criptografia em repouso e política de retenção.
- [ ] Não logar corpo das respostas nem dados fiscais.
- [ ] Tratar MAED (multa por atraso) com notificação e DARF.
- [ ] Revisão LGPD (dados de contribuintes e procuração).

Documentação oficial (em construção, revisar antes de produção): https://docs-integrarfb.estaleiro.serpro.gov.br/servicos/simples-nacional/pgdasd2027/

Prazo: uso da API a partir de 01/02/2027, para o PA 01/2027. Cliente base: `pgdasd2027/` (commit local `fd871b2`, branch `claude/receita-federal-codigo-sistema-plssli`).

## PGDAS-D 2027: tratamento de erros e mensagens da API

- [ ] Mapear códigos HTTP: 400, 401, 403 (sem procuração), 404, 429, 500, 503, 504.
- [ ] Mapear mensagens `MSG_ISN_*` (ex.: 002 entrada inválida, 003 declaração inexistente, 004 Selic não cadastrada -> aguardar próximo dia útil).
- [ ] Retry com backoff só para operações idempotentes (consulta, gerar DAS).
- [ ] Mensagens amigáveis ao usuário.

Documentação oficial (em construção, revisar antes de produção): https://docs-integrarfb.estaleiro.serpro.gov.br/servicos/simples-nacional/pgdasd2027/

Prazo: uso da API a partir de 01/02/2027, para o PA 01/2027. Cliente base: `pgdasd2027/` (commit local `fd871b2`, branch `claude/receita-federal-codigo-sistema-plssli`).

## PGDAS-D 2027: revisar contra a documentação final antes de fev/2027

A documentação do Serpro está marcada "em construção" (changelog só tem a versão 1.0.0).
- [ ] Reler referência, serviços e mensagens antes da entrada em produção (01/02/2027).
- [ ] Atualizar `pgdasd2027/` conforme mudanças; acompanhar notas de lançamento.
- [ ] Rodar `python3 -I pgdasd2027/tests/test_pgdasd2027.py`.

Documentação oficial (em construção, revisar antes de produção): https://docs-integrarfb.estaleiro.serpro.gov.br/servicos/simples-nacional/pgdasd2027/

Prazo: uso da API a partir de 01/02/2027, para o PA 01/2027. Cliente base: `pgdasd2027/` (commit local `fd871b2`, branch `claude/receita-federal-codigo-sistema-plssli`).

