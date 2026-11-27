def ranking_consumo(modulos):
    ordenados = sorted(modulos, key=lambda modulo: (-modulo[1], modulo[0]))
    return [nombre for nombre, _ in ordenados]
