# se para en el primer fallo
def avisar(evento, tripulantes, mensajero):
    """Manda el evento a quien toca y devuelve los nombres a los que no se pudo avisar.

    evento: {"texto": str, "urgente": bool}
    tripulantes: lista de {"nombre": str, "de_guardia": bool}
    mensajero: un objeto con enviar(nombre, texto), que lanza ConnectionError si no llega
    """
    fallidos = []
    for t in tripulantes:
        if not (evento["urgente"] or t["de_guardia"]):
            continue
        texto = ("URGENTE: " if evento["urgente"] else "") + evento["texto"]
        try:
            mensajero.enviar(t["nombre"], texto)
        except ConnectionError:
            fallidos.append(t["nombre"])
            break
    return fallidos
