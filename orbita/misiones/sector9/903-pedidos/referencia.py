def informe_pedidos(pedidos, clientes):
    nombres = {cliente["id"]: cliente["nombre"] for cliente in clientes}
    return [(p["id"], nombres.get(p["cliente"], "desconocido"), p["total"]) for p in pedidos]
