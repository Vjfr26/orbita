# agregar algo que ya estaba pisa la cantidad en vez de sumarla
def agregar(carrito, producto, cantidad=1):
    if cantidad <= 0:
        raise ValueError("La cantidad tiene que ser mayor que 0")
    nuevo = dict(carrito)
    nuevo[producto] = cantidad
    return nuevo


def total(carrito, precios):
    suma = 0
    for producto, cantidad in carrito.items():
        if producto not in precios:
            raise KeyError(f"No hay precio para «{producto}»")
        suma += precios[producto] * cantidad
    return round(suma, 2)
