"""De-para de atividades (até 2026 <-> a partir de 2027)."""
import json
import os

_ARQ = os.path.join(os.path.dirname(__file__), "data", "de_para_atividades.json")
_cache = None


def _dados():
    global _cache
    if _cache is None:
        with open(_ARQ, encoding="utf-8") as f:
            _cache = json.load(f)
    return _cache


def _busca(lista, codigo):
    for item in lista:
        if item["codigo"] == str(codigo):
            return item
    return None


def antiga_para_nova(codigo):
    """Atividade até 2026 -> candidatas a partir de 2027.

    Retorna lista de códigos novos (str). Lista vazia = sem correspondência direta
    (a atividade deixou de existir e precisa de decisão manual). Códigos como
    "1 ou 3" são devolvidos separados: o usuário escolhe conforme a operação.
    """
    item = _busca(_dados()["antiga_para_nova"], codigo)
    if not item:
        raise KeyError(f"atividade antiga desconhecida: {codigo}")
    saida = []
    for r in item["relacionadas"]:
        saida += [c.strip() for c in r["codigo"].replace(" ou ", ",").split(",") if c.strip()]
    return saida


def nova_para_antiga(codigo):
    item = _busca(_dados()["nova_para_antiga"], codigo)
    if not item:
        raise KeyError(f"atividade nova desconhecida: {codigo}")
    return [r["codigo"] for r in item["relacionadas"]]
