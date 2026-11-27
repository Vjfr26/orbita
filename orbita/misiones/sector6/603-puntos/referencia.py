from dataclasses import dataclass


@dataclass(frozen=True)
class Punto:
    x: int
    y: int


def visitados(ruta):
    """Los puntos distintos de la ruta, en el orden en que se visitaron por primera vez."""
    vistos = {}
    for punto in ruta:
        vistos.setdefault(punto, None)
    return list(vistos)
