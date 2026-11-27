def rutas(n):
    if n < 0:
        return 0
    hace3, hace2, hace1 = 0, 0, 1
    for _ in range(n):
        hace3, hace2, hace1 = hace2, hace1, hace1 + hace2 + hace3
    return hace1
