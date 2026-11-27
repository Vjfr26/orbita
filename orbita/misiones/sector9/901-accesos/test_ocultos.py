import random
import time
from collections import Counter

from accesos import duplicados


def test_sin_repetidos():
    assert duplicados([str(i) for i in range(1000)]) == []
    assert duplicados([]) == []


def test_el_orden_es_el_de_la_primera_repeticion():
    assert duplicados(["x", "y", "z", "z", "y", "x", "x"]) == ["z", "y", "x"]


def test_resultado_con_muchos():
    azar = random.Random(7)
    tarjetas = [azar.randrange(50_000) for _ in range(200_000)]
    repetidas, segundos = cronometrar(duplicados, tarjetas)
    cuenta = Counter(tarjetas)
    assert set(repetidas) == {t for t, n in cuenta.items() if n > 1}
    assert len(repetidas) == len(set(repetidas))
    assert segundos < 1, f"tarda {segundos:.2f} s; tiene que bajar de 1 s"


def cronometrar(funcion, *argumentos):
    inicio = time.perf_counter()
    resultado = funcion(*argumentos)
    return resultado, time.perf_counter() - inicio
