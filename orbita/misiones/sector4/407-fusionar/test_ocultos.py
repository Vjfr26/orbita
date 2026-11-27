from ajustes_luces import fusionar


def test_tres_niveles():
    base = {"a": {"b": {"c": 1, "d": 2}}}
    assert fusionar(base, {"a": {"b": {"d": 9}}}) == {"a": {"b": {"c": 1, "d": 9}}}


def test_un_valor_que_deja_de_ser_diccionario():
    assert fusionar({"luces": {"pasillo": 30}}, {"luces": "apagadas"}) == {"luces": "apagadas"}


def test_diccionario_nuevo():
    assert fusionar({}, {"luces": {"hangar": 50}}) == {"luces": {"hangar": 50}}


def test_no_toca_la_base():
    base = {"luces": {"pasillo": 30, "cocina": 80}}
    resultado = fusionar(base, {"luces": {"pasillo": 10}})
    resultado["luces"]["cocina"] = 0
    assert base == {"luces": {"pasillo": 30, "cocina": 80}}


def test_no_toca_los_cambios():
    cambios = {"luces": {"hangar": 50}}
    resultado = fusionar({}, cambios)
    resultado["luces"]["hangar"] = 0
    assert cambios == {"luces": {"hangar": 50}}
