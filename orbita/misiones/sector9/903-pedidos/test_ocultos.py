import random
import time

from pedidos import informe_pedidos


def test_orden_y_nombres():
    azar = random.Random(3)
    clientes = [{"id": f"C{i}", "nombre": f"n{i}"} for i in range(30_000)]
    azar.shuffle(clientes)
    pedidos = [{"id": i, "cliente": f"C{(i * 7) % 31_000}", "total": i} for i in range(60_000)]
    filas, segundos = cronometrar(informe_pedidos, pedidos, clientes)
    assert [f[0] for f in filas] == list(range(60_000))
    for i in (0, 1, 4428, 59_999):
        c = (i * 7) % 31_000
        assert filas[i] == (i, f"n{c}" if c < 30_000 else "desconocido", i)
    assert segundos < 1, f"tarda {segundos:.2f} s; tiene que bajar de 1 s"


def test_sin_clientes_ni_pedidos():
    assert informe_pedidos([], [{"id": 1, "nombre": "Ana"}]) == []
    assert informe_pedidos([{"id": 1, "cliente": 1, "total": 2}], []) == [(1, "desconocido", 2)]


def cronometrar(funcion, *argumentos):
    inicio = time.perf_counter()
    resultado = funcion(*argumentos)
    return resultado, time.perf_counter() - inicio
