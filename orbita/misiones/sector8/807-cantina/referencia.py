from decimal import ROUND_HALF_UP, Decimal

CENTIMO = Decimal("0.01")


def total_ticket(lineas, descuento=0):
    """lineas: lista de (precio, unidades), con el precio como texto. descuento: porcentaje."""
    total = sum((Decimal(precio) * unidades for precio, unidades in lineas), Decimal(0))
    total *= 1 - Decimal(str(descuento)) / 100
    return total.quantize(CENTIMO, rounding=ROUND_HALF_UP)


def repartir(total, personas):
    centimos = int((Decimal(total) * 100).to_integral_value(rounding=ROUND_HALF_UP))
    parte, sobra = divmod(centimos, personas)
    return [(Decimal(parte + (1 if i < sobra else 0)) / 100).quantize(CENTIMO) for i in range(personas)]
