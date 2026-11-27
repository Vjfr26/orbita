def total_pedido(lineas):
    total = 0
    for linea in lineas:
        bruto = linea["precio"] * linea["cantidad"]
        total += bruto * (1 - linea.get("descuento", 0) / 100)
    return round(total, 2)
