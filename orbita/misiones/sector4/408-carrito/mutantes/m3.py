# acepta cantidades de 0 o negativas
def agregar(carrito, producto, cantidad=1):
    nuevo = dict(carrito)
    nuevo[producto] = nuevo.get(producto, 0) + cantidad
    return nuevo


def total(carrito, precios):
    suma = 0
    for producto, cantidad in carrito.items():
        if producto not in precios:
            raise KeyError(f"No hay precio para «{producto}»")
        suma += precios[producto] * cantidad
    return round(suma, 2)
