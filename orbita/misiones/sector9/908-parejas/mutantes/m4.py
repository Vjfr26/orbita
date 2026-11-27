# lenta: cuenta con list.count en cada paso
from collections import Counter


def parejas_que_suman(pesos, objetivo):
    """Cuántas parejas de cajas distintas (i < j) suman justo el objetivo."""
    parejas = 0
    for i, peso in enumerate(pesos):
        parejas += pesos[:i].count(objetivo - peso)
    return parejas
