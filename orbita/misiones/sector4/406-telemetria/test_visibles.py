from telemetria import a_json


def test_claves_en_orden():
    assert a_json({"temperatura": 21.5, "modulo": "cocina"}) == '{"modulo": "cocina", "temperatura": 21.5}'


def test_acentos():
    assert a_json({"zona": "Bahía"}) == '{"zona": "Bahía"}'
