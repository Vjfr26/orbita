import pytest

import ajustes
from ajustes import cargar_ajustes


def escribir(tmp_path, texto):
    ruta = tmp_path / "ajustes.json"
    ruta.write_text(texto, encoding="utf-8")
    return ruta


def test_clave_desconocida(tmp_path):
    with pytest.raises(ValueError, match="volumen"):
        cargar_ajustes(escribir(tmp_path, '{"volumen": 3}'))


@pytest.mark.parametrize("brillo", [-1, 101, 250])
def test_brillo_fuera_de_rango(tmp_path, brillo):
    with pytest.raises(ValueError, match="brillo"):
        cargar_ajustes(escribir(tmp_path, f'{{"brillo": {brillo}}}'))


def test_json_roto(tmp_path):
    with pytest.raises(ValueError):
        cargar_ajustes(escribir(tmp_path, '{"brillo": 40,'))


def test_varios_ajustes_y_por_defecto_intacto(tmp_path):
    r = cargar_ajustes(escribir(tmp_path, '{"idioma": "pt", "alarma": false, "brillo": 100}'))
    assert r == {"brillo": 100, "idioma": "pt", "alarma": False}
    assert ajustes.POR_DEFECTO == {"brillo": 70, "idioma": "es", "alarma": True}
