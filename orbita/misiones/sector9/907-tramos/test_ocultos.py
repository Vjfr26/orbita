import random
import time

from tramos import clasificar, contar_por_tramo, tramo


def test_sin_cortes():
    assert tramo(5, []) == 0
    assert contar_por_tramo([1, 2], []) == [2]


def test_contar():
    assert contar_por_tramo([1, 10, 11, 25, 40, 40], [10, 20, 30]) == [1, 2, 1, 2]


def test_resultado_grande():
    azar = random.Random(77)
    cortes = sorted(azar.sample(range(500_000), 5_000))
    valores = [azar.randrange(500_000) for _ in range(100_000)] + cortes[:50]
    resultado, segundos = cronometrar(clasificar, valores, cortes)
    for i in range(0, len(valores), 4999):
        v = valores[i]
        assert resultado[i] == sum(1 for c in cortes if c <= v)
    assert segundos < 1, f"tarda {segundos:.2f} s; tiene que bajar de 1 s"


def test_contar_grande():
    azar = random.Random(5)
    cortes = sorted(azar.sample(range(100_000), 5_000))
    valores = [azar.randrange(100_000) for _ in range(100_000)]
    cuenta, segundos = cronometrar(contar_por_tramo, valores, cortes)
    assert sum(cuenta) == 100_000 and len(cuenta) == 5_001
    assert segundos < 1, f"tarda {segundos:.2f} s; tiene que bajar de 1 s"


def cronometrar(funcion, *argumentos):
    inicio = time.perf_counter()
    resultado = funcion(*argumentos)
    return resultado, time.perf_counter() - inicio
