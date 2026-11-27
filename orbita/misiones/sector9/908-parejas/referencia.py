import random
import time

from parejas import parejas_que_suman


def test_pocas_cajas():
    assert parejas_que_suman([1, 2, 3, 4], 5) == 2


def test_repetidos():
    assert parejas_que_suman([5, 5, 5], 10) == 3
    assert parejas_que_suman([2, 2, 8, 8], 10) == 4


def test_un_numero_no_se_empareja_consigo():
    assert parejas_que_suman([5], 10) == 0
    assert parejas_que_suman([5, 1], 10) == 0


def test_sin_parejas():
    assert parejas_que_suman([], 3) == 0
    assert parejas_que_suman([1, 1, 1], 5) == 0


def test_doscientos_mil():
    azar = random.Random(8)
    pesos = [azar.randrange(1, 1000) for _ in range(200_000)]
    inicio = time.perf_counter()
    parejas_que_suman(pesos, 1000)
    assert time.perf_counter() - inicio < 1
