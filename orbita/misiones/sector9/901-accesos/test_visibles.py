import random
import time

from accesos import duplicados


def test_pocos_accesos():
    assert duplicados(["A7", "B2", "A7", "C1", "B2", "A7"]) == ["A7", "B2"]


def test_un_dia_entero():
    azar = random.Random(901)
    tarjetas = [f"T{azar.randrange(150_000)}" for _ in range(200_000)]
    repetidas, segundos = cronometrar(duplicados, tarjetas)
    assert len(repetidas) == len(set(repetidas)) > 1000
    assert segundos < 1, f"tarda {segundos:.2f} s con 200 000 accesos; tiene que bajar de 1 s"


def cronometrar(funcion, *argumentos):
    inicio = time.perf_counter()
    resultado = funcion(*argumentos)
    return resultado, time.perf_counter() - inicio
