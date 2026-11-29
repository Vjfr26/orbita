def mas_cercano(distancias):
    if len(distancias) == 0:
        return None
    cercano = distancias[0]
    for d in distancias:
        if d < cercano:
            cercano = d
    return cercano
