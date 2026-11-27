def duplicados(tarjetas):
    vistas = set()
    ya_repetidas = set()
    repetidas = []
    for t in tarjetas:
        if t in vistas and t not in ya_repetidas:
            ya_repetidas.add(t)
            repetidas.append(t)
        vistas.add(t)
    return repetidas
