import itertools

from vigilante import primeras_alertas


def test_archivo_de_ayer():
    assert primeras_alertas([3, 9, 1, 12, 15, 2], 8, 2) == [9, 12]


def test_en_directo():
    sensores = (x % 100 for x in itertools.count())
    assert primeras_alertas(sensores, 97, 3) == [98, 99, 98]
