# acepta letras
def nif_valido(nif):
    nif = str(nif).replace(" ", "")
    if len(nif) != 9:
        return False
    if nif[0] not in "1235689":
        return False
    cifras = [int(c) if c.isdigit() else 0 for c in nif]
    suma = sum(c * peso for c, peso in zip(cifras[:8], range(9, 1, -1)))
    resto = suma % 11
    control = 0 if resto < 2 else 11 - resto
    return cifras[8] == control or not nif[8].isdigit()
