from nif import nif_valido


def test_un_nif_bueno():
    assert nif_valido("123456789")
