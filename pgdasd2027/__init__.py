"""Cliente da API PGDAS-D 2027 (Receita Integra / Serpro). Só biblioteca padrão."""
from .client import PgdasdClient
from .erros import (PgdasdError, PgdasdValidacaoError, PgdasdHttpError,
                    PgdasdNegocioError)
from . import dominio, depara

__all__ = ["PgdasdClient", "PgdasdError", "PgdasdValidacaoError",
           "PgdasdHttpError", "PgdasdNegocioError", "dominio", "depara"]
