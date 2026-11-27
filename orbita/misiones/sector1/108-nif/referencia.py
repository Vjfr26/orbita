from nif import nif_valido


def test_bueno():
    assert nif_valido("123456789")


def test_con_espacios():
    assert nif_valido("123 456 789")


def test_control_cero():
    assert nif_valido("500000000")


def test_corto():
    assert not nif_valido("12345678")


def test_letras():
    assert not nif_valido("12345678X")


def test_primera_cifra_no_valida():
    assert not nif_valido("412345676")


def test_control_equivocado():
    assert not nif_valido("123456788")
