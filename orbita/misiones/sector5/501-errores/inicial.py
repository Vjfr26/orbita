def contar_errores(ruta):
    total = 0
    with open(ruta) as f:
        for linea in f:
            if "ERROR" in linea:
                total += 1
    return total
