import pytest

from informes import guardar_informe


def test_escribe_las_lineas(tmp_path):
    ruta = tmp_path / "informe.txt"
    guardar_informe(ruta, ["turno de noche", "sin incidencias"])
    assert ruta.read_text(encoding="utf-8") == "turno de noche\nsin incidencias\n"


def test_si_falla_no_destroza_el_anterior(tmp_path):
    ruta = tmp_path / "informe.txt"
    ruta.write_text("informe de ayer\n", encoding="utf-8")
    with pytest.raises(TypeError):
        guardar_informe(ruta, ["hoy", None])
    assert ruta.read_text(encoding="utf-8") == "informe de ayer\n"
