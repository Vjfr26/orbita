from datetime import datetime

import turnos


def test_por_la_mañana(monkeypatch):
    monkeypatch.setattr(turnos, "ahora", lambda: datetime(2026, 11, 27, 9, 30))
    assert turnos.turno_actual() == "mañana"
