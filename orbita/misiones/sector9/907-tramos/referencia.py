from bisect import bisect_right


def tramo(valor, cortes):
    """cortes: límites ordenados. Tramo 0 por debajo del primero, len(cortes) desde el último."""
    return bisect_right(cortes, valor)


def clasificar(valores, cortes):
    return [bisect_right(cortes, v) for v in valores]


def contar_por_tramo(valores, cortes):
    cuenta = [0] * (len(cortes) + 1)
    for i in clasificar(valores, cortes):
        cuenta[i] += 1
    return cuenta
