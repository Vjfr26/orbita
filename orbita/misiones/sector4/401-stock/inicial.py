def recibir(stock, entregas):
    for producto, cantidad in entregas:
        stock[producto] += cantidad
    return stock
