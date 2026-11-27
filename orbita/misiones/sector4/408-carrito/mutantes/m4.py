# un producto sin precio sale gratis
def agregar(carrito, producto, cantidad=1):
    if cantidad <= 0:
        raise ValueError("La cantidad tiene que ser mayor que 0")
    nuevo = dict(carrito)
    nuevo[producto] = nuevo.get(producto, 0) + cantidad
    return nuevo


def total(carrito, precios):
    suma = 0
    for producto, cantidad in carrito.items():
        suma += precios.get(producto, 0) * cantidad
    return round(suma, 2)
