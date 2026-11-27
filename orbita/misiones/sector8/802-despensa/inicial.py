def quitar_caducados(productos, hoy):
    quitados = 0
    for producto in productos:
        if producto["caduca"] < hoy:
            productos.remove(producto)
            quitados += 1
    return quitados
