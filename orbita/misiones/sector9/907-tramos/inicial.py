def tramo(valor, cortes):
    """cortes: límites ordenados. Tramo 0 por debajo del primero, len(cortes) desde el último."""
    for i, corte in enumerate(cortes):
        if valor < corte:
            return i
    return len(cortes)


def clasificar(valores, cortes):
    return [tramo(v, cortes) for v in valores]


def contar_por_tramo(valores, cortes):
    cuenta = [0] * (len(cortes) + 1)
    for i in range(len(cuenta)):
        cuenta[i] = clasificar(valores, cortes).count(i)
    return cuenta
