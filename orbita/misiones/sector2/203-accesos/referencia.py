def limpiar_accesos(tarjetas):
    vistas = set()
    limpias = []
    for tarjeta in tarjetas:
        if tarjeta not in vistas:
            vistas.add(tarjeta)
            limpias.append(tarjeta)
    return limpias
