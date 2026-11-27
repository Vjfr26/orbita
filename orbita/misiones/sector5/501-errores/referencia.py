def contar_errores(ruta):
    total = 0
    with open(ruta, encoding="utf-8") as f:
        for linea in f:
            partes = linea.split()
            if len(partes) >= 3 and partes[2] == "ERROR":
                total += 1
    return total
