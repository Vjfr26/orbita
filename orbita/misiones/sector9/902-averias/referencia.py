from collections import Counter


def mas_comunes(averias, n):
    conteo = sorted(Counter(averias).items(), key=lambda par: (-par[1], par[0]))
    return [averia for averia, _ in conteo[:n]]
