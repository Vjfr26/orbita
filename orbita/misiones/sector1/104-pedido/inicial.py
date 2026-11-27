def total_pedido(lineas):
    total = 0
    for linea in lineas:
        total += linea["precio"] * linea["cantidad"]
    return total
