PARTICULAS = {"de", "da", "do", "das", "dos", "del", "la", "las", "los", "y", "e"}


def _capitalizar(palabra):
    return "-".join(trozo[:1].upper() + trozo[1:] for trozo in palabra.split("-"))


def normalizar(nombre):
    palabras = nombre.lower().split()
    resultado = []
    for i, palabra in enumerate(palabras):
        if i > 0 and palabra in PARTICULAS:
            resultado.append(palabra)
        else:
            resultado.append(_capitalizar(palabra))
    return " ".join(resultado)
