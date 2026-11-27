from calendario import es_bisiesto


def test_1900():
    assert not es_bisiesto(1900)


def test_2000():
    assert es_bisiesto(2000)


def test_2400():
    assert es_bisiesto(2400)
