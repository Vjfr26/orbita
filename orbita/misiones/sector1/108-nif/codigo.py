def nif_valido(nif):
    """NIF portugués: 9 cifras, empieza por 1, 2, 3, 5, 6, 8 o 9, y la última es de control."""
    nif = str(nif).replace(" ", "")
    if len(nif) != 9 or not nif.isdigit():
        return False
    if nif[0] not in "1235689":
        return False
    suma = sum(int(cifra) * peso for cifra, peso in zip(nif[:8], range(9, 1, -1)))
    resto = suma % 11
    control = 0 if resto < 2 else 11 - resto
    return int(nif[8]) == control
