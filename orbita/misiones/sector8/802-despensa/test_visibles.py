from datetime import date

from despensa import quitar_caducados

HOY = date(2026, 11, 27)


def test_dos_caducados_seguidos():
    despensa = [
        {"nombre": "yogur", "caduca": date(2026, 11, 20)},
        {"nombre": "leche", "caduca": date(2026, 11, 25)},
        {"nombre": "arroz", "caduca": date(2027, 5, 1)},
    ]
    assert quitar_caducados(despensa, HOY) == 2
    assert [p["nombre"] for p in despensa] == ["arroz"]
