TIPOS = (6, 13, 23)


def precio_con_iva(precio, iva=23):
    if precio < 0:
        raise ValueError("El precio no puede ser negativo")
    if iva not in TIPOS:
        raise ValueError(f"IVA {iva} no existe en Portugal")
    return round(precio * (1 + iva / 100), 2)
