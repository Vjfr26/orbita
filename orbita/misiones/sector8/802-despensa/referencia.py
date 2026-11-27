def quitar_caducados(productos, hoy):
    antes = len(productos)
    productos[:] = [p for p in productos if p["caduca"] >= hoy]
    return antes - len(productos)
