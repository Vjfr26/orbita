def leer_despensa(ruta):
    filas = []
    with open(ruta, encoding="utf-8") as f:
        for linea in f:
            producto, cantidad, precio = linea.split(",")
            filas.append({"producto": producto, "cantidad": cantidad, "precio": precio})
    return filas
