def por_modulo(tripulantes):
    grupos = {}
    for persona in tripulantes:
        grupos[persona["modulo"]] = [persona["nombre"]]
    return grupos
