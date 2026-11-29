def guardar(inventario, cosa, cantidad):
    # Si cosa ya está en el inventario, súmale la cantidad; si no, añádela
    inventario[cosa] = cantidad
    return inventario
