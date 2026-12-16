import json
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from pgdasd2027 import (PgdasdClient, PgdasdHttpError, PgdasdNegocioError,  # noqa: E402
                        PgdasdValidacaoError, depara)
from pgdasd2027.client import cnpj_valido  # noqa: E402

CNPJ = "11222333000181"  # CNPJ válido de teste


class Fake:
    def __init__(self, *respostas):
        self.respostas, self.chamadas = list(respostas), []

    def __call__(self, url, corpo, headers, timeout):
        self.chamadas.append((url, json.loads(corpo), headers))
        return self.respostas.pop(0)


def cli(*resp, **kw):
    f = Fake(*resp)
    return PgdasdClient(token="T0K", autor=CNPJ, transporte=f, espera=0, **kw), f


class T(unittest.TestCase):
    def test_cnpj(self):
        self.assertTrue(cnpj_valido(CNPJ))
        self.assertFalse(cnpj_valido("11222333000182"))
        self.assertFalse(cnpj_valido("00000000000000"))

    def test_envelope_gerar_das(self):
        ok = (200, json.dumps({"status": 200, "mensagens": [], "dados": json.dumps({"x": 1})}).encode())
        c, f = cli(ok)
        r = c.gerar_das(CNPJ, 202701, "20270331")
        self.assertEqual(r["dados"], {"x": 1})
        url, corpo, h = f.chamadas[0]
        self.assertTrue(url.endswith("/gerar-das"))
        self.assertEqual(corpo["pedidoDados"]["idServico"], "GERARDAS12")
        self.assertEqual(corpo["contribuinte"], {"numero": CNPJ, "tipo": 2})
        self.assertIsInstance(corpo["pedidoDados"]["dados"], str)  # string escapada
        self.assertEqual(json.loads(corpo["pedidoDados"]["dados"]),
                         {"periodoApuracao": "202701", "dataConsolidacao": "20270331"})
        self.assertEqual(h["Authorization"], "Bearer T0K")

    def test_token_fora_do_repr(self):
        c, _ = cli()
        self.assertNotIn("T0K", repr(c))

    def test_pa_anterior_2027_rejeitado(self):
        c, _ = cli()
        with self.assertRaises(PgdasdValidacaoError):
            c.gerar_das(CNPJ, 202612)

    def test_retry_em_503_e_sucesso(self):
        ok = (200, b'{"mensagens":[],"dados":"{}"}')
        c, f = cli((503, b""), ok)
        c.gerar_das(CNPJ, 202701)
        self.assertEqual(len(f.chamadas), 2)

    def test_entregar_nao_retenta(self):
        c, f = cli((504, b""), (200, b"{}"))
        decl = {"tipoDeclaracao": 1, "receitaPaMercadoInterno": 10, "receitaPaMercadoExterno": 0}
        with self.assertRaises(PgdasdHttpError) as e:
            c.entregar_declaracao(CNPJ, 202701, decl, transmitir=True)
        self.assertEqual(e.exception.status, 504)
        self.assertEqual(len(f.chamadas), 1)

    def test_entregar_simula_por_padrao(self):
        c, f = cli((200, b'{"mensagens":[],"dados":"{}"}'))
        c.entregar_declaracao(CNPJ, 202701,
                              {"tipoDeclaracao": 1, "receitaPaMercadoInterno": 1, "receitaPaMercadoExterno": 0})
        dados = json.loads(f.chamadas[0][1]["pedidoDados"]["dados"])
        self.assertIs(dados["indicadorTransmissao"], False)

    def test_erro_negocio(self):
        msg = {"codigo": "EntradaIncorreta-PGDASD2027-MSG_ISN_002", "texto": "inválido"}
        c, _ = cli((200, json.dumps({"mensagens": [msg], "dados": ""}).encode()))
        with self.assertRaises(PgdasdNegocioError):
            c.consultar_declaracao_recibo(CNPJ, "00000000202701001")

    def test_401_nao_retenta(self):
        c, f = cli((401, b""))
        with self.assertRaises(PgdasdHttpError):
            c.gerar_das(CNPJ, 202701)
        self.assertEqual(len(f.chamadas), 1)

    def test_validacao_declaracao(self):
        c, _ = cli()
        base = {"tipoDeclaracao": 1, "receitaPaMercadoInterno": 1, "receitaPaMercadoExterno": 0}
        for ruim in ({**base, "tipoDeclaracao": 3}, {**base, "receitaPaMercadoInterno": -1},
                     {**base, "valorFixoIcms": 0},
                     {**base, "atividades": [{"idAtividade": 99, "receitasAtividade": [1]}]}):
            with self.assertRaises(PgdasdValidacaoError):
                c.entregar_declaracao(CNPJ, 202701, ruim)

    def test_depara(self):
        self.assertEqual(depara.antiga_para_nova("4"), ["1", "3"])
        self.assertEqual(depara.antiga_para_nova("2"), [])
        with self.assertRaises(KeyError):
            depara.antiga_para_nova("999")


if __name__ == "__main__":
    unittest.main()
