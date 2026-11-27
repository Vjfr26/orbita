import time

from tunel import rutas


def test_cinco_mil_tramos():
    valor, segundos = cronometrar(rutas, 5000)
    assert valor % 1_000_000_007 == 965592141
    assert segundos < 1, f"tarda {segundos:.2f} s; tiene que bajar de 1 s"


def test_negativo():
    assert rutas(-3) == 0


def test_cumple_la_regla():
    for n in (100, 777, 1500):
        assert rutas(n) == rutas(n - 1) + rutas(n - 2) + rutas(n - 3)


def cronometrar(funcion, *argumentos):
    inicio = time.perf_counter()
    resultado = funcion(*argumentos)
    return resultado, time.perf_counter() - inicio
