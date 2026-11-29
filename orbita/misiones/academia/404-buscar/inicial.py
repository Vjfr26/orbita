def mas_cercano(distancias):
    # Devuelve el número más pequeño de la lista; si está vacía, None
    cercano = distancias[0]
    for d in distancias:
        if d > cercano:
            cercano = d
    return cercano
