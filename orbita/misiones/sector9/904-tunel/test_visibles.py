import time

from tunel import rutas


def test_pocos_tramos():
    assert [rutas(n) for n in range(6)] == [1, 1, 2, 4, 7, 13]
    assert rutas(10) == 274


def test_sesenta_tramos():
    valor, segundos = cronometrar(rutas, 60)
    assert valor == 4_680_045_560_037_375
    assert segundos < 1, f"tarda {segundos:.2f} s; tiene que bajar de 1 s"


def cronometrar(funcion, *argumentos):
    inicio = time.perf_counter()
    resultado = funcion(*argumentos)
    return resultado, time.perf_counter() - inicio
