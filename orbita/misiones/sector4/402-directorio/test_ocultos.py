from directorio import por_modulo


def test_sin_modulo():
    assert por_modulo([{"nombre": "Leo"}]) == {"sin asignar": ["Leo"]}


def test_modulo_vacio():
    gente = [{"nombre": "Leo", "modulo": None}, {"nombre": "Bia", "modulo": ""}]
    assert por_modulo(gente) == {"sin asignar": ["Bia", "Leo"]}


def test_nadie():
    assert por_modulo([]) == {}


def test_varios_modulos_y_personas():
    gente = [
        {"nombre": "Sofía", "modulo": "hangar"},
        {"nombre": "Ana", "modulo": "cocina"},
        {"nombre": "Bruno", "modulo": "hangar"},
        {"nombre": "Carla", "modulo": "hangar"},
    ]
    assert por_modulo(gente) == {"hangar": ["Bruno", "Carla", "Sofía"], "cocina": ["Ana"]}
