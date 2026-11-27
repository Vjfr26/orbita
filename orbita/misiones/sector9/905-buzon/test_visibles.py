import time

from buzon import Buzon


def test_urgentes_primero():
    b = Buzon()
    b.recibir("informe diario")
    b.recibir("fuga en el módulo 2", urgente=True)
    b.recibir("menú de la semana")
    assert [b.siguiente() for _ in range(3)] == ["fuga en el módulo 2", "informe diario", "menú de la semana"]
    assert b.siguiente() is None


def vaciar_lleno(n):
    b = Buzon()
    for i in range(n):
        b.recibir(i, urgente=i % 10 == 0)
    return [b.siguiente() for _ in range(n)]


def test_doscientos_mil():
    salida, segundos = cronometrar(vaciar_lleno, 200_000)
    assert salida[:3] == [0, 10, 20]
    assert segundos < 1, f"tarda {segundos:.2f} s; tiene que bajar de 1 s"


def cronometrar(funcion, *argumentos):
    inicio = time.perf_counter()
    resultado = funcion(*argumentos)
    return resultado, time.perf_counter() - inicio
