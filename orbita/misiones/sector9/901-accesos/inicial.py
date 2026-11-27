def duplicados(tarjetas):
    vistas = []
    repetidas = []
    for t in tarjetas:
        if t in vistas and t not in repetidas:
            repetidas.append(t)
        vistas.append(t)
    return repetidas
