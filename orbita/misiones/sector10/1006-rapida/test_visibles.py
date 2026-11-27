import time

import pytest

from bodega import Bodega, BodegaLlena, Paquete


def test_sigue_funcionando():
    b = Bodega(100)
    b.cargar(Paquete("A", 60, "Fobos"))
    b.cargar(Paquete("B", 30, "Marte"))
    with pytest.raises(BodegaLlena):
        b.cargar(Paquete("C", 20, "Fobos"))
    assert b.descargar("A").peso == 60
    assert b.peso_total() == pytest.approx(30)


def test_cien_mil_paquetes():
    paquetes = [Paquete(f"P{i:06d}", 1 + i % 9, "Fobos" if i % 2 else "Marte") for i in range(100_000)]

    def trabajar():
        b = Bodega(10**9)
        for p in paquetes:
            b.cargar(p)
        for i in range(0, 100_000, 10):
            b.buscar(f"P{i:06d}")
        return b

    b, segundos = cronometrar(trabajar)
    assert len(b) == 100_000
    assert segundos < 1, f"tarda {segundos:.2f} s; tiene que bajar de 1 s"


def cronometrar(funcion, *argumentos):
    inicio = time.perf_counter()
    resultado = funcion(*argumentos)
    return resultado, time.perf_counter() - inicio
