def huecos_libres(mapa):
    huecos = []
    for fila in mapa:
        for columna in fila:
            if columna == ".":
                huecos.append((fila, columna))
    return huecos
