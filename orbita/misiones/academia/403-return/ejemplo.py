def doble(n):
    return n * 2


resultado = doble(4)
print(resultado)
print(doble(10) + 1)


def con_print(n):
    print(n * 2)        # lo escribe, pero no lo devuelve


x = con_print(4)
print(x)                # None: no ha devuelto nada
