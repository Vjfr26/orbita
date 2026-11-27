def recibir(stock, entregas):
    nuevo = dict(stock)
    for producto, cantidad in entregas:
        nuevo[producto] = nuevo.get(producto, 0) + cantidad
    return nuevo
