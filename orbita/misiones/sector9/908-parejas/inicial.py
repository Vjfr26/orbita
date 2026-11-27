from parejas import parejas_que_suman


def test_pocas_cajas():
    assert parejas_que_suman([1, 2, 3, 4], 5) == 2
