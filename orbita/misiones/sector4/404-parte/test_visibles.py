from partes import leer_parte


def test_parte_completo():
    texto = '{"nave": "Albatros", "tripulacion": 4, "carga": [{"tipo": "agua", "kg": 120}, {"tipo": "piezas", "kg": 35.5}]}'
    assert leer_parte(texto) == {"nave": "Albatros", "tripulacion": 4, "kg_totales": 155.5}


def test_sin_carga():
    assert leer_parte('{"nave": "Garza", "tripulacion": 2}') == {"nave": "Garza", "tripulacion": 2, "kg_totales": 0}
