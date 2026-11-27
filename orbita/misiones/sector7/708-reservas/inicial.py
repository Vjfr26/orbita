from datetime import date

import pytest

from reservas import Agenda, ReservaInvalida


def test_reservar_quita_la_hora_de_libres():
    agenda = Agenda()
    agenda.reservar(date(2026, 11, 27), 9, "Ana")
    assert 9 not in agenda.libres(date(2026, 11, 27))
