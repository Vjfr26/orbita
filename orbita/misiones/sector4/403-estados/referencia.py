ESTADOS = ("ok", "aviso", "fallo")


def estados_por_dia(eventos):
    resumen = {}
    for evento in eventos:
        estado = evento["estado"]
        if estado not in ESTADOS:
            raise ValueError(f"Estado desconocido: {estado}")
        dia = resumen.setdefault(evento["fecha"], dict.fromkeys(ESTADOS, 0))
        dia[estado] += 1
    return resumen
