def plano_vacio(filas, columnas):
    return [["."] * columnas] * filas


def aparcar(plano, fila, columna, nave):
    plano[fila][columna] = nave


def dibujar(plano):
    return "\n".join("".join(fila) for fila in plano)
