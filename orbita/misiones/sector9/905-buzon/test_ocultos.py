import time

from buzon import Buzon


def test_len_y_vacio():
    b = Buzon()
    assert len(b) == 0 and b.siguiente() is None
    b.recibir("a")
    b.recibir("b", urgente=True)
    assert len(b) == 2
    b.siguiente()
    assert len(b) == 1


def test_orden_completo():
    b = Buzon()
    for i in range(1000):
        b.recibir(i, urgente=i % 3 == 0)
    salida = [b.siguiente() for _ in range(1000)]
    assert salida == [i for i in range(1000) if i % 3 == 0] + [i for i in range(1000) if i % 3]


def test_mezclando_entradas_y_salidas():
    b = Buzon()
    b.recibir("n1")
    b.recibir("u1", urgente=True)
    assert b.siguiente() == "u1"
    b.recibir("u2", urgente=True)
    b.recibir("n2")
    assert [b.siguiente() for _ in range(3)] == ["u2", "n1", "n2"]


def test_mucho_trafico():
    def trafico():
        b = Buzon()
        sacados = 0
        for i in range(300_000):
            b.recibir(i, urgente=i % 7 == 0)
            if i % 3 == 0:
                b.siguiente()
                sacados += 1
        return len(b)

    quedan, segundos = cronometrar(trafico)
    assert quedan == 200_000
    assert segundos < 1, f"tarda {segundos:.2f} s; tiene que bajar de 1 s"


def cronometrar(funcion, *argumentos):
    inicio = time.perf_counter()
    resultado = funcion(*argumentos)
    return resultado, time.perf_counter() - inicio
