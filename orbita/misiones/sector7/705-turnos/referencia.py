from datetime import datetime

import pytest

import turnos


def a_las(monkeypatch, hora, minuto=0):
    monkeypatch.setattr(turnos, "ahora", lambda: datetime(2026, 11, 27, hora, minuto))


@pytest.mark.parametrize("hora, minuto, turno", [
    (5, 59, "noche"), (6, 0, "mañana"), (13, 59, "mañana"), (14, 0, "tarde"),
    (21, 59, "tarde"), (22, 0, "noche"), (0, 30, "noche"),
])
def test_turno(monkeypatch, hora, minuto, turno):
    a_las(monkeypatch, hora, minuto)
    assert turnos.turno_actual() == turno


@pytest.mark.parametrize("hora, minuto, faltan", [
    (13, 45, 15), (14, 0, 480), (23, 0, 420), (2, 0, 240), (21, 30, 30),
])
def test_relevo(monkeypatch, hora, minuto, faltan):
    a_las(monkeypatch, hora, minuto)
    assert turnos.minutos_para_el_relevo() == faltan
