from itertools import zip_longest


def estantes_descuadrados(esperado, contado):
    descuadres = []
    for estante, (debe, hay) in enumerate(zip_longest(esperado, contado, fillvalue=0), start=1):
        if hay != debe:
            descuadres.append((estante, hay - debe))
    return descuadres
