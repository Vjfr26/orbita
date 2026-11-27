from nombres import normalizar


def test_particula_al_principio():
    assert normalizar("de la cruz") == "De la Cruz"


def test_con_guion():
    assert normalizar("ana-sofía pires") == "Ana-Sofía Pires"


def test_portugues():
    assert normalizar("JOÃO DOS SANTOS E SOUSA") == "João dos Santos e Sousa"


def test_vacio():
    assert normalizar("") == ""
    assert normalizar("   ") == ""
