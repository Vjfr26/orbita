import pytest

from informes import guardar_informe


def test_sustituye_el_anterior(tmp_path):
    ruta = tmp_path / "informe.txt"
    ruta.write_text("viejo\n", encoding="utf-8")
    guardar_informe(ruta, ["nuevo"])
    assert ruta.read_text(encoding="utf-8") == "nuevo\n"


def test_sin_lineas(tmp_path):
    ruta = tmp_path / "informe.txt"
    guardar_informe(ruta, [])
    assert ruta.read_text(encoding="utf-8") == ""


def test_no_deja_temporales(tmp_path):
    ruta = tmp_path / "informe.txt"
    guardar_informe(ruta, ["uno"])
    with pytest.raises(TypeError):
        guardar_informe(ruta, ["dos", 3])
    assert [p.name for p in tmp_path.iterdir()] == ["informe.txt"]
    assert ruta.read_text(encoding="utf-8") == "uno\n"


def test_acentos(tmp_path):
    ruta = tmp_path / "informe.txt"
    guardar_informe(ruta, ["Presión estable", "Atenção"])
    assert ruta.read_text(encoding="utf-8") == "Presión estable\nAtenção\n"
