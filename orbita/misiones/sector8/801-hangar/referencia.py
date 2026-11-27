def plano_vacio(filas, columnas):
    return [["."] * columnas for _ in range(filas)]


def aparcar(plano, fila, columna, nave):
    if plano[fila][columna] != ".":
        raise ValueError(f"la casilla {fila},{columna} ya la ocupa {plano[fila][columna]}")
    plano[fila][columna] = nave


def dibujar(plano):
    return "\n".join("".join(fila) for fila in plano)
