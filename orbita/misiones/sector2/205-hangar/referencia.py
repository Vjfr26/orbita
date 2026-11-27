def huecos_libres(mapa):
    huecos = []
    for fila, linea in enumerate(mapa):
        for columna, celda in enumerate(linea):
            if celda == ".":
                huecos.append((fila, columna))
    return huecos
