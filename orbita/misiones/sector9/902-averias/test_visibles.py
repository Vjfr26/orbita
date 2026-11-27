import random
import time

from averias import mas_comunes


def test_pocas():
    partes = ["filtro", "bomba", "filtro", "luz", "bomba", "filtro"]
    assert mas_comunes(partes, 2) == ["filtro", "bomba"]


def test_un_año_de_partes():
    azar = random.Random(902)
    partes = [f"avería {azar.randrange(30_000)}" for _ in range(300_000)]
    resultado, segundos = cronometrar(mas_comunes, partes, 5)
    assert len(resultado) == 5
    assert segundos < 1, f"tarda {segundos:.2f} s con 300 000 partes; tiene que bajar de 1 s"


def cronometrar(funcion, *argumentos):
    inicio = time.perf_counter()
    resultado = funcion(*argumentos)
    return resultado, time.perf_counter() - inicio
