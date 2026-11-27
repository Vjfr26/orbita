import random
import time

from tramos import clasificar, tramo


def test_bordes():
    cortes = [10, 20, 30]
    assert [tramo(v, cortes) for v in (5, 10, 15, 20, 30, 99)] == [0, 1, 1, 2, 3, 3]


def test_cien_mil_lecturas():
    azar = random.Random(907)
    cortes = sorted(azar.sample(range(1_000_000), 5_000))
    valores = [azar.randrange(1_000_000) for _ in range(100_000)]
    resultado, segundos = cronometrar(clasificar, valores, cortes)
    assert len(resultado) == 100_000
    assert segundos < 1, f"tarda {segundos:.2f} s; tiene que bajar de 1 s"


def cronometrar(funcion, *argumentos):
    inicio = time.perf_counter()
    resultado = funcion(*argumentos)
    return resultado, time.perf_counter() - inicio
