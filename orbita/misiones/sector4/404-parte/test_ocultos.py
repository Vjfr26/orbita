import pytest

from partes import leer_parte


def test_sin_tripulacion():
    assert leer_parte('{"nave": "Gaviota", "carga": []}') == {"nave": "Gaviota", "tripulacion": 0, "kg_totales": 0}


def test_bulto_sin_kg():
    texto = '{"nave": "Cormorán", "tripulacion": 1, "carga": [{"tipo": "cartas"}, {"tipo": "agua", "kg": 3}]}'
    assert leer_parte(texto)["kg_totales"] == 3


def test_json_cortado():
    with pytest.raises(ValueError, match="no es JSON válido"):
        leer_parte('{"nave": "Albatros", "tripula')


def test_sin_nave():
    with pytest.raises(ValueError, match="falta la nave"):
        leer_parte('{"tripulacion": 3}')
