# empareja una caja consigo misma
from collections import Counter


def parejas_que_suman(pesos, objetivo):
    """Cuántas parejas de cajas distintas (i < j) suman justo el objetivo."""
    vistos = Counter()
    parejas = 0
    for peso in pesos:
        vistos[peso] += 1
        parejas += vistos[objetivo - peso]
    return parejas
