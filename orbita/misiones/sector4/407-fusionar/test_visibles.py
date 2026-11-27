from ajustes_luces import fusionar


def test_claves_sueltas():
    assert fusionar({"a": 1}, {"b": 2}) == {"a": 1, "b": 2}


def test_anidado():
    base = {"luces": {"pasillo": 30, "cocina": 80}, "modo": "día"}
    cambios = {"luces": {"pasillo": 10}}
    assert fusionar(base, cambios) == {"luces": {"pasillo": 10, "cocina": 80}, "modo": "día"}
