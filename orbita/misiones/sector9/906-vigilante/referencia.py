from itertools import islice


def primeras_alertas(lecturas, umbral, n):
    if n <= 0:
        return []
    return list(islice((x for x in lecturas if x > umbral), n))
