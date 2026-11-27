def precio_final(precio, cantidad, descuento=0):
    total = precio * cantidad * (1 - descuento / 100)
    print(round(total, 2))
