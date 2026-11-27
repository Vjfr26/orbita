from datetime import date

import pytest

from diario import Diario

HOY = date(2026, 11, 27)
AYER = date(2026, 11, 26)


@pytest.fixture
def diario(tmp_path):
    return Diario(tmp_path / "diario.txt")


def test_anotar_y_leer(diario):
    diario.anotar("revisión de filtros", HOY)
    assert diario.leer() == ["revisión de filtros"]


def test_no_borra_lo_anterior(diario):
    diario.anotar("uno", HOY)
    diario.anotar("dos", HOY)
    assert diario.leer() == ["uno", "dos"]


def test_sin_archivo_no_hay_entradas(diario):
    assert diario.leer() == []


def test_saltos_de_linea(diario):
    diario.anotar("fuga\nen el módulo 3", HOY)
    assert diario.leer() == ["fuga en el módulo 3"]


def test_por_dia(diario):
    diario.anotar("ayer", AYER)
    diario.anotar("hoy", HOY)
    assert diario.leer(HOY) == ["hoy"]


def test_vacia(diario):
    with pytest.raises(ValueError):
        diario.anotar("   ", HOY)
