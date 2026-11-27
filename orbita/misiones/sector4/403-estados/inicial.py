def estados_por_dia(eventos):
    resumen = {}
    for evento in eventos:
        resumen[evento["fecha"]] = {evento["estado"]: 1}
    return resumen
