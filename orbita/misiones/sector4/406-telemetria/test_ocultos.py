from datetime import date, datetime

import pytest

from telemetria import a_json


def test_hora():
    assert a_json({"hora": datetime(2026, 11, 27, 8, 30)}) == '{"hora": "2026-11-27T08:30:00"}'


def test_fecha():
    assert a_json({"dia": date(2026, 11, 27)}) == '{"dia": "2026-11-27"}'


def test_conjunto():
    assert a_json({"alarmas": {"humo", "fuga"}}) == '{"alarmas": ["fuga", "humo"]}'


def test_anidado():
    datos = {"sensor": {"hora": datetime(2026, 1, 2, 3, 4, 5), "valor": 7}}
    assert a_json(datos) == '{"sensor": {"hora": "2026-01-02T03:04:05", "valor": 7}}'


def test_algo_que_no_se_puede_guardar():
    with pytest.raises(TypeError):
        a_json({"raro": object()})
