class PgdasdError(Exception):
    """Base de todos os erros do cliente."""


class PgdasdValidacaoError(PgdasdError, ValueError):
    """Entrada inválida detectada localmente, antes de chamar a API."""


class PgdasdHttpError(PgdasdError):
    """Resposta HTTP de erro (400/401/403/404/429/500/503/504 ou rede)."""

    def __init__(self, status, mensagens=None, corpo=None):
        self.status = status
        self.mensagens = mensagens or []
        self.corpo = corpo
        txt = "; ".join(m.get("texto", "") for m in self.mensagens if isinstance(m, dict))
        super().__init__(f"HTTP {status}" + (f": {txt}" if txt else ""))

    @property
    def retentavel(self):
        return self.status in (0, 429, 503, 504)


class PgdasdNegocioError(PgdasdHttpError):
    """Erro de negócio devolvido pelo PGDAS-D (ex.: EntradaIncorreta-...-MSG_ISN_002)."""
