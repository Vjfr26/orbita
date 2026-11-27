from directorio import por_modulo


def test_dos_en_el_mismo_modulo():
    gente = [{"nombre": "Rui", "modulo": "laboratorio"}, {"nombre": "Ana", "modulo": "laboratorio"}]
    assert por_modulo(gente) == {"laboratorio": ["Ana", "Rui"]}


def test_modulos_distintos():
    gente = [{"nombre": "Ana", "modulo": "cocina"}, {"nombre": "Rui", "modulo": "hangar"}]
    assert por_modulo(gente) == {"cocina": ["Ana"], "hangar": ["Rui"]}
