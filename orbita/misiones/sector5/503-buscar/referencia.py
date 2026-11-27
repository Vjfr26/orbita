import unicodedata


def _plano(texto):
    separado = unicodedata.normalize("NFD", texto.casefold())
    return "".join(c for c in separado if not unicodedata.combining(c))


def buscar(lineas, termino):
    buscado = _plano(termino)
    return [linea for linea in lineas if buscado in _plano(linea)]
