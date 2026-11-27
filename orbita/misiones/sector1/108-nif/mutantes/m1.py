# no comprueba que tenga 9 cifras
def nif_valido(nif):
    nif = str(nif).replace(" ", "")
    if not nif.isdigit():
        return False
    if nif[0] not in "1235689":
        return False
    suma = sum(int(cifra) * peso for cifra, peso in zip(nif[:8], range(9, 1, -1)))
    resto = suma % 11
    control = 0 if resto < 2 else 11 - resto
    return len(nif) > 8 and int(nif[-1]) == control or len(nif) < 9
