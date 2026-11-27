import time

import pytest

from bodega import Bodega, Paquete, PaqueteDuplicado


def test_descargar_y_pesar_muchas_veces():
    b = Bodega(10**9)
    for i in range(100_000):
        b.cargar(Paquete(f"P{i}", 2, "Fobos"))

    def trabajar():
        for i in range(0, 100_000, 2):
            b.descargar(f"P{i}")
            b.peso_total()
        return b.peso_total()

    peso, segundos = cronometrar(trabajar)
    assert peso == pytest.approx(100_000)
    assert len(b) == 50_000
    assert segundos < 1, f"tarda {segundos:.2f} s; tiene que bajar de 1 s"


def test_duplicados_con_muchos():
    b = Bodega(10**9)
    for i in range(50_000):
        b.cargar(Paquete(f"P{i}", 1, "Fobos"))
    with pytest.raises(PaqueteDuplicado):
        b.cargar(Paquete("P49999", 1, "Marte"))


def test_el_orden_de_carga_se_mantiene(tmp_path):
    b = Bodega(1000)
    for codigo in ["Z", "A", "M", "B"]:
        b.cargar(Paquete(codigo, 1, "Fobos"))
    b.descargar("M")
    b.guardar(tmp_path / "b.json")
    otra = Bodega.desde_archivo(tmp_path / "b.json")
    assert [p.codigo for p in otra.paquetes] == ["Z", "A", "B"]
    assert otra.informe().endswith("0% ocupado")


def cronometrar(funcion, *argumentos):
    inicio = time.perf_counter()
    resultado = funcion(*argumentos)
    return resultado, time.perf_counter() - inicio
