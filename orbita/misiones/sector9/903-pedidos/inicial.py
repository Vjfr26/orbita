def informe_pedidos(pedidos, clientes):
    filas = []
    for pedido in pedidos:
        nombre = "desconocido"
        for cliente in clientes:
            if cliente["id"] == pedido["cliente"]:
                nombre = cliente["nombre"]
                break
        filas.append((pedido["id"], nombre, pedido["total"]))
    return filas
