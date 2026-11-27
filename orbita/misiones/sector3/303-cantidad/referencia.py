def leer_cantidad(texto):
    try:
        cantidad = int(texto)
    except ValueError:
        raise ValueError("La cantidad tiene que ser un número entero") from None
    if cantidad <= 0:
        raise ValueError("La cantidad tiene que ser mayor que 0")
    if cantidad > 999:
        raise ValueError("Como mucho 999 unidades por pedido")
    return cantidad
