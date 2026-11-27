def rutas(n):
    if n < 0:
        return 0
    if n == 0:
        return 1
    return rutas(n - 1) + rutas(n - 2) + rutas(n - 3)
