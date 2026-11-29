def guardar(inventario, cosa, cantidad):
    if cosa in inventario:
        inventario[cosa] += cantidad
    else:
        inventario[cosa] = cantidad
    return inventario
