# el total no tiene en cuenta las cantidades
def agregar(carrito, producto, cantidad=1):
    if cantidad <= 0:
        raise ValueError("La cantidad tiene que ser mayor que 0")
    nuevo = dict(carrito)
    nuevo[producto] = nuevo.get(producto, 0) + cantidad
    return nuevo


def total(carrito, precios):
    suma = 0
    for producto, cantidad in carrito.items():
        if producto not in precios:
            raise KeyError(f"No hay precio para «{producto}»")
        suma += precios[producto]
    return round(suma, 2)
