# lenta: prueba todas las parejas
from collections import Counter


def parejas_que_suman(pesos, objetivo):
    """Cuántas parejas de cajas distintas (i < j) suman justo el objetivo."""
    parejas = 0
    for i in range(len(pesos)):
        for j in range(i + 1, len(pesos)):
            if pesos[i] + pesos[j] == objetivo:
                parejas += 1
    return parejas
