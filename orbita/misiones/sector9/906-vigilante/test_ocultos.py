import itertools

from vigilante import primeras_alertas


def test_se_acaba_antes():
    assert primeras_alertas([1, 50, 2], 10, 5) == [50]
    assert primeras_alertas([], 10, 5) == []


def test_no_lee_de_mas():
    leidas = []

    def sensores():
        for x in itertools.count():
            leidas.append(x)
            yield x

    assert primeras_alertas(sensores(), 4, 2) == [5, 6]
    assert len(leidas) == 7


def test_cero_no_lee_nada():
    def sensores_rotos():
        raise AssertionError("no hacía falta leer nada")
        yield

    assert primeras_alertas(sensores_rotos(), 0, 0) == []


def test_flujo_enorme():
    sensores = (x % 1000 for x in itertools.count())
    assert primeras_alertas(sensores, 998, 1000)[:2] == [999, 999]
