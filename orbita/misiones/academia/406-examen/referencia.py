def avisos(inventario):
    lista = []
    for cosa, cantidad in inventario.items():
        if cantidad < 5:
            lista.append(f"Queda poco: {cosa} ({cantidad})")
    return lista
