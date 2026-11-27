import random
import time

from pedidos import informe_pedidos


def test_pocos():
    clientes = [{"id": 1, "nombre": "Ana"}, {"id": 2, "nombre": "Bruno"}]
    pedidos = [{"id": "P1", "cliente": 2, "total": 30}, {"id": "P2", "cliente": 9, "total": 5}]
    assert informe_pedidos(pedidos, clientes) == [("P1", "Bruno", 30), ("P2", "desconocido", 5)]


def test_muchos():
    azar = random.Random(903)
    clientes = [{"id": i, "nombre": f"cliente {i}"} for i in range(30_000)]
    pedidos = [{"id": f"P{i}", "cliente": azar.randrange(30_000), "total": i % 97} for i in range(60_000)]
    filas, segundos = cronometrar(informe_pedidos, pedidos, clientes)
    assert len(filas) == 60_000
    assert segundos < 1, f"tarda {segundos:.2f} s; tiene que bajar de 1 s"


def cronometrar(funcion, *argumentos):
    inicio = time.perf_counter()
    resultado = funcion(*argumentos)
    return resultado, time.perf_counter() - inicio
