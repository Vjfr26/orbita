# se olvida de que con resto 0 o 1 el control es 0
def nif_valido(nif):
    nif = str(nif).replace(" ", "")
    if len(nif) != 9 or not nif.isdigit():
        return False
    if nif[0] not in "1235689":
        return False
    suma = sum(int(cifra) * peso for cifra, peso in zip(nif[:8], range(9, 1, -1)))
    control = 11 - suma % 11
    return int(nif[8]) == control
