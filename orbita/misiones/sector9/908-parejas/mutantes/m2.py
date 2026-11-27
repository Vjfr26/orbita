# cada caja sólo cuenta una pareja
from collections import Counter


def parejas_que_suman(pesos, objetivo):
    """Cuántas parejas de cajas distintas (i < j) suman justo el objetivo."""
    vistos = Counter()
    parejas = 0
    for peso in pesos:
        parejas += min(1, vistos[objetivo - peso])
        vistos[peso] += 1
    return parejas
