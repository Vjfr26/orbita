import random
import time
from collections import Counter

from averias import mas_comunes


def test_empates_alfabeticos():
    partes = ["valvula", "bomba", "filtro", "bomba", "valvula", "filtro", "luz"]
    assert mas_comunes(partes, 3) == ["bomba", "filtro", "valvula"]


def test_piden_mas_de_las_que_hay():
    assert mas_comunes(["a", "b", "a"], 10) == ["a", "b"]
    assert mas_comunes([], 3) == []


def test_grande_y_correcto():
    azar = random.Random(29)
    partes = [f"a{min(azar.randrange(40_000), azar.randrange(40_000))}" for _ in range(300_000)]
    resultado, segundos = cronometrar(mas_comunes, partes, 10)
    cuenta = Counter(partes)
    esperado = [a for a, _ in sorted(cuenta.items(), key=lambda p: (-p[1], p[0]))[:10]]
    assert resultado == esperado
    assert segundos < 1, f"tarda {segundos:.2f} s; tiene que bajar de 1 s"


def cronometrar(funcion, *argumentos):
    inicio = time.perf_counter()
    resultado = funcion(*argumentos)
    return resultado, time.perf_counter() - inicio
