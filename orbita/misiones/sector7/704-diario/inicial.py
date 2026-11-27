from datetime import date

import pytest

from diario import Diario


def test_anotar_y_leer(tmp_path):
    d = Diario(tmp_path / "diario.txt")
    d.anotar("revisión de filtros", date(2026, 11, 27))
    assert d.leer() == ["revisión de filtros"]
