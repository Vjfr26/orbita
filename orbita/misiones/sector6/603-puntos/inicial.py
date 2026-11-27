class Punto:
    def __init__(self, x, y):
        self.x = x
        self.y = y


def visitados(ruta):
    """Los puntos distintos de la ruta, en el orden en que se visitaron por primera vez."""
    vistos = []
    for punto in ruta:
        if punto not in vistos:
            vistos.append(punto)
    return vistos
