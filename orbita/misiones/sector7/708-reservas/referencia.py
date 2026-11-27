from datetime import date, timedelta

import pytest

from reservas import Agenda, ReservaInvalida

LUNES = date(2026, 11, 23)


@pytest.fixture
def agenda():
    return Agenda()


def test_reservar_quita_la_hora_de_libres(agenda):
    agenda.reservar(LUNES, 9, "Ana")
    assert 9 not in agenda.libres(LUNES)
    assert len(agenda.libres(LUNES)) == 14


def test_libres_de_un_dia_vacio(agenda):
    assert agenda.libres(LUNES) == list(range(7, 22))


@pytest.mark.parametrize("hora", [7, 21])
def test_primera_y_ultima_hora(agenda, hora):
    agenda.reservar(LUNES, hora, "Ana")


@pytest.mark.parametrize("hora", [6, 22])
def test_fuera_de_horario(agenda, hora):
    with pytest.raises(ReservaInvalida):
        agenda.reservar(LUNES, hora, "Ana")


def test_hora_ocupada(agenda):
    agenda.reservar(LUNES, 9, "Ana")
    with pytest.raises(ReservaInvalida):
        agenda.reservar(LUNES, 9, "Bruno")
    assert agenda.reservas[(LUNES, 9)] == "Ana"


def test_tres_por_semana(agenda):
    for i in range(3):
        agenda.reservar(LUNES + timedelta(days=i), 9, "Ana")
    with pytest.raises(ReservaInvalida):
        agenda.reservar(LUNES + timedelta(days=4), 9, "Ana")
    agenda.reservar(LUNES + timedelta(days=7), 9, "Ana")
    agenda.reservar(LUNES + timedelta(days=4), 9, "Bruno")


def test_la_semana_lleva_su_año(agenda):
    for i in range(3):
        agenda.reservar(date(2025, 11, 24) + timedelta(days=i), 9, "Ana")
    agenda.reservar(LUNES, 9, "Ana")


def test_cancelar(agenda):
    agenda.reservar(LUNES, 9, "Ana")
    with pytest.raises(ReservaInvalida):
        agenda.cancelar(LUNES, 9, "Bruno")
    agenda.cancelar(LUNES, 9, "Ana")
    assert 9 in agenda.libres(LUNES)
