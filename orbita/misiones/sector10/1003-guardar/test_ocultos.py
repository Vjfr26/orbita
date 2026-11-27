import json

import pytest

from bodega import Bodega, Paquete


def llena():
    b = Bodega(500)
    for i, destino in enumerate(["Ío", "Fobos", "Calisto", "Fobos"]):
        b.cargar(Paquete(f"P{9 - i}", 10 + i, destino))
    return b


def test_el_json_se_lee_a_mano(tmp_path):
    ruta = tmp_path / "bodega.json"
    llena().guardar(ruta)
    texto = ruta.read_text(encoding="utf-8")
    assert "Ío" in texto
    datos = json.loads(texto)
    assert datos["capacidad"] == 500
    assert datos["paquetes"][0] == {"codigo": "P9", "peso": 10, "destino": "Ío"}
    assert [p["codigo"] for p in datos["paquetes"]] == ["P9", "P8", "P7", "P6"]


def test_se_va_la_luz_a_mitad(tmp_path, monkeypatch):
    ruta = tmp_path / "bodega.json"
    llena().guardar(ruta)
    antes = ruta.read_text(encoding="utf-8")

    def corte(*args, **kwargs):
        raise OSError("se fue la luz")

    monkeypatch.setattr(json, "dump", corte)
    monkeypatch.setattr(json, "dumps", corte)
    b = Bodega(900)
    b.cargar(Paquete("NUEVO", 1, "Marte"))
    with pytest.raises(OSError):
        b.guardar(ruta)
    assert ruta.read_text(encoding="utf-8") == antes


def test_bodega_vacia(tmp_path):
    ruta = tmp_path / "vacia.json"
    Bodega(50).guardar(ruta)
    otra = Bodega.desde_archivo(ruta)
    assert len(otra) == 0 and otra.capacidad == 50


def test_abrir_y_seguir_trabajando(tmp_path):
    ruta = tmp_path / "bodega.json"
    llena().guardar(ruta)
    b = Bodega.desde_archivo(ruta)
    b.descargar("P8")
    b.guardar(ruta)
    assert len(Bodega.desde_archivo(ruta)) == 3
