"""Dados de domínio — https://docs-integrarfb.estaleiro.serpro.gov.br/servicos/simples-nacional/pgdasd2027/dados_de_dominio/"""

TRIBUTOS = {1001: "IRPJ", 1002: "CSLL", 1006: "INSS/CPP", 1007: "ICMS",
            1008: "IPI", 1010: "ISS", 333333: "CBS", 2756: "IBS"}
TIPO_DECLARACAO = {1: "Original", 2: "Retificadora"}
QUALIFICACAO_TRIBUTARIA = {
    1: "Decisão Judicial - Trânsito em julgado", 3: "Lançamento de Ofício",
    4: "Imunidade", 5: "Isenção", 7: "Isenção cesta básica",
    9: "Substituição Tributária", 10: "Não Incidência",
    11: "Tributação Monofásica",
    12: "Antecipação com Encerramento de Tributação - ICMS",
    13: "Retenção de ISS"}
MOTIVO_EXIGIBILIDADE_SUSPENSA = {
    1: "Liminar em Mandado de Segurança", 2: "Depósito Judicial",
    3: "Antecipação de Tutela", 4: "Liminar em Medida Cautelar",
    5: "Depósito Administrativo", 6: "Outros"}
ATIVIDADES = {  # id -> descrição resumida (14 atividades a partir de 2027)
    1: "Revenda/venda de mercadorias industrializadas - Anexo I",
    2: "Demais bens materiais, sem incidência de ICMS - Anexo I",
    3: "Industrializadas, incentivo Zona Franca de Manaus - Anexo II",
    4: "Demais bens materiais, ZFM, sem ICMS - Anexo II",
    5: "Transporte intermunicipal/interestadual (art. 17, VI, LC 123) - Anexo III",
    6: "Serviços de comunicação - Anexo III",
    7: "Serviços com ISS, exclusivamente Anexo III",
    8: "Serviços contábeis com ISS fixo em guia do Município - Anexo III",
    9: "Serviços sujeitos ao Fator R - Anexo III ou V",
    10: "Transporte municipal de passageiros (16.01 LC 116) - Anexo III",
    11: "Locação de bens móveis/serviços sem incidência de ISS - Anexo III",
    12: "Construção civil 7.02 e 7.05 LC 116 - Anexo III",
    13: "Construção civil 7.02 e 7.05 LC 116 - Anexo IV",
    14: "Prestação de serviços - Anexo IV"}
TIPO_CONTRIBUINTE_PJ = 2
PA_MINIMO = 202701
