"""Cliente HTTP do PGDAS-D 2027 via Receita Integra.

Referência: https://docs-integrarfb.estaleiro.serpro.gov.br/servicos/simples-nacional/pgdasd2027/referencia/
(documentação "em construção" na data de escrita — revisar contra a versão final).

O token NUNCA é logado nem incluído em mensagens de erro.
"""
import base64
import json
import os
import re
import time
import urllib.error
import urllib.request

from . import dominio
from .erros import PgdasdHttpError, PgdasdNegocioError, PgdasdValidacaoError

BASE_URL = "https://api.receitafederal.gov.br/pgdasd2027/v1"
ID_SISTEMA = "PGDASD2027"
VERSAO = "1.0"
SERVICOS = {
    "consultar": ("/consultar-declaracao-recibo", "CONSDECREC13"),
    "entregar": ("/entregar-declaracao", "TRANSDECLARACAO11"),
    "gerar_das": ("/gerar-das", "GERARDAS12"),
}


def cnpj_valido(cnpj):
    """Valida 14 dígitos numéricos e os dígitos verificadores."""
    if not isinstance(cnpj, str) or not re.fullmatch(r"\d{14}", cnpj) or len(set(cnpj)) == 1:
        return False
    for n in (12, 13):
        pesos = list(range(n - 7, 1, -1)) + list(range(9, 1, -1))
        soma = sum(int(d) * p for d, p in zip(cnpj[:n], pesos))
        dv = 11 - soma % 11
        if int(cnpj[n]) != (0 if dv >= 10 else dv):
            return False
    return True


def _exige_cnpj(valor, campo="cnpj"):
    if not cnpj_valido(valor):
        raise PgdasdValidacaoError(f"{campo} inválido (14 dígitos, sem formatação, com DV): {valor!r}")


def _exige_pa(pa):
    if not re.fullmatch(r"\d{6}", str(pa)) or not 1 <= int(str(pa)[4:]) <= 12:
        raise PgdasdValidacaoError(f"período de apuração inválido (AAAAMM): {pa!r}")
    if int(pa) < dominio.PA_MINIMO:
        raise PgdasdValidacaoError(f"PGDAS-D 2027 só aceita PA >= {dominio.PA_MINIMO}: {pa}")


class PgdasdClient:
    def __init__(self, token=None, autor=None, base_url=BASE_URL, timeout=60,
                 tentativas=3, espera=1.5, transporte=None):
        """
        token   : Bearer do Receita Integra (padrão: env PGDASD2027_TOKEN).
        autor   : CPF/CNPJ do titular das credenciais (padrão: env PGDASD2027_AUTOR).
        transporte(url, corpo_bytes, headers, timeout) -> (status, bytes): injetável p/ testes.
        """
        self._token = token or os.environ.get("PGDASD2027_TOKEN")
        self.autor = autor or os.environ.get("PGDASD2027_AUTOR")
        if not self._token:
            raise PgdasdValidacaoError("token ausente (PGDASD2027_TOKEN)")
        if not self.autor or not re.fullmatch(r"\d{11}|\d{14}", self.autor):
            raise PgdasdValidacaoError("autor deve ser CPF (11) ou CNPJ (14) só com dígitos")
        self.base_url = base_url.rstrip("/")
        self.timeout, self.tentativas, self.espera = timeout, tentativas, espera
        self._transporte = transporte or self._http

    def __repr__(self):
        return f"PgdasdClient(autor={self.autor!r}, base_url={self.base_url!r}, token=***)"

    # --- transporte ---------------------------------------------------
    @staticmethod
    def _http(url, corpo, headers, timeout):
        req = urllib.request.Request(url, data=corpo, headers=headers, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.status, r.read()
        except urllib.error.HTTPError as e:
            return e.code, e.read()
        except (urllib.error.URLError, TimeoutError, OSError):
            return 0, b""

    def _chamar(self, chave, cnpj, dados, retentar):
        caminho, id_servico = SERVICOS[chave]
        _exige_cnpj(cnpj, "contribuinte")
        tipo_autor = 2 if len(self.autor) == 14 else 1
        corpo = json.dumps({
            "autorPedidoDados": {"numero": self.autor, "tipo": tipo_autor},
            "contribuinte": {"numero": cnpj, "tipo": dominio.TIPO_CONTRIBUINTE_PJ},
            "pedidoDados": {"idSistema": ID_SISTEMA, "idServico": id_servico,
                            "versaoSistema": VERSAO,
                            # a API exige "dados" como string JSON escapada
                            "dados": json.dumps(dados, separators=(",", ":"))},
        }).encode()
        headers = {"Content-Type": "application/json", "Accept": "application/json",
                   "Authorization": f"Bearer {self._token}"}
        max_t = self.tentativas if retentar else 1
        for i in range(max_t):
            status, bruto = self._transporte(self.base_url + caminho, corpo, headers, self.timeout)
            try:
                resp = json.loads(bruto) if bruto else {}
            except ValueError:
                resp = {}
            msgs = resp.get("mensagens") or []
            if status == 200:
                return self._extrai(resp, msgs)
            erro = PgdasdHttpError(status, msgs, None)
            if erro.retentavel and i < max_t - 1:
                time.sleep(self.espera * (2 ** i))
                continue
            raise erro

    @staticmethod
    def _extrai(resp, msgs):
        dados = resp.get("dados")
        if isinstance(dados, str) and dados:
            try:
                dados = json.loads(dados)
            except ValueError:
                raise PgdasdHttpError(200, msgs, "campo dados não é JSON válido")
        # mensagens de negócio: "[EntradaIncorreta-...]" / "[Erro-...]"
        for m in msgs:
            cod = str(m.get("codigo", "")) if isinstance(m, dict) else ""
            if cod.startswith(("Erro", "EntradaIncorreta")):
                raise PgdasdNegocioError(400, msgs)
        return {"mensagens": msgs, "dados": dados}

    # --- serviços -----------------------------------------------------
    def consultar_declaracao_recibo(self, cnpj, numero_declaracao):
        """CONSDECREC13. `numero_declaracao`: 17 caracteres."""
        if not isinstance(numero_declaracao, str) or len(numero_declaracao) != 17:
            raise PgdasdValidacaoError("numeroDeclaracao deve ter 17 caracteres")
        return self._chamar("consultar", cnpj, {"numeroDeclaracao": numero_declaracao}, True)

    def gerar_das(self, cnpj, periodo_apuracao, data_consolidacao=None):
        """GERARDAS12. `data_consolidacao` AAAAMMDD (futura), opcional."""
        pa = str(periodo_apuracao)
        _exige_pa(pa)
        dados = {"periodoApuracao": pa}
        if data_consolidacao:
            if not re.fullmatch(r"\d{8}", str(data_consolidacao)):
                raise PgdasdValidacaoError("dataConsolidacao deve ser AAAAMMDD")
            dados["dataConsolidacao"] = str(data_consolidacao)
        return self._chamar("gerar_das", cnpj, dados, True)

    def entregar_declaracao(self, cnpj, pa, declaracao, transmitir=False,
                            comparar=False, valores_para_comparacao=None):
        """TRANSDECLARACAO11. Por segurança, `transmitir=False` por padrão:
        a API só devolve os valores devidos, sem transmitir (simulação).

        Não há nova tentativa automática: um 504 pode ter transmitido a
        declaração; consulte antes de reenviar (regra: se já houve transmissão,
        a próxima deve ser retificadora, tipoDeclaracao=2).
        """
        _exige_pa(pa)
        self._valida_declaracao(declaracao)
        if comparar and not valores_para_comparacao and valores_para_comparacao != []:
            raise PgdasdValidacaoError("indicadorComparacao exige valoresParaComparacao")
        dados = {"cnpjCompleto": cnpj, "pa": int(pa), "indicadorTransmissao": bool(transmitir),
                 "indicadorComparacao": bool(comparar), "declaracao": declaracao}
        if valores_para_comparacao is not None:
            dados["valoresParaComparacao"] = valores_para_comparacao
        return self._chamar("entregar", cnpj, dados, False)

    @staticmethod
    def _valida_declaracao(d):
        if not isinstance(d, dict):
            raise PgdasdValidacaoError("declaracao deve ser dict")
        if d.get("tipoDeclaracao") not in dominio.TIPO_DECLARACAO:
            raise PgdasdValidacaoError("tipoDeclaracao deve ser 1 (original) ou 2 (retificadora)")
        for k in ("receitaPaMercadoInterno", "receitaPaMercadoExterno"):
            v = d.get(k)
            if not isinstance(v, (int, float)) or isinstance(v, bool) or v < 0:
                raise PgdasdValidacaoError(f"{k} obrigatório e >= 0")
        for k in ("valorFixoIcms", "valorFixoIss"):
            if d.get(k) is not None and d[k] <= 0:
                raise PgdasdValidacaoError(f"{k} deve ser > 0 quando informado")
        for a in d.get("atividades") or []:
            if a.get("idAtividade") not in dominio.ATIVIDADES:
                raise PgdasdValidacaoError(f"idAtividade inválido: {a.get('idAtividade')!r}")
            if not a.get("receitasAtividade"):
                raise PgdasdValidacaoError("atividade exige ao menos uma receitasAtividade")
            for r in a["receitasAtividade"]:
                _exige_cnpj(r.get("estabelecimento"), "estabelecimento")
        no = d.get("naoOptante")
        if no is not None:
            for k in ("esferaAdm", "uf", "codMunicipio", "processo"):
                if not no.get(k):
                    raise PgdasdValidacaoError(f"naoOptante.{k} obrigatório")


def salvar_pdf(arquivo_b64, destino):
    """Decodifica um campo `pdf` (base64) e grava em `destino`."""
    with open(destino, "wb") as f:
        f.write(base64.b64decode(arquivo_b64, validate=True))
