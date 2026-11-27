def total_ticket(lineas, descuento=0):
    """lineas: lista de (precio, unidades), con el precio como texto. descuento: porcentaje."""
    total = 0
    for precio, unidades in lineas:
        total += float(precio) * unidades
    total = total * (1 - descuento / 100)
    return round(total, 2)


def repartir(total, personas):
    parte = round(total / personas, 2)
    return [parte] * personas
