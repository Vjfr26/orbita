def reparto_guardias(tripulantes, dias):
    if not tripulantes:
        return []
    return [tripulantes[dia % len(tripulantes)] for dia in range(dias)]
