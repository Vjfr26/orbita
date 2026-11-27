from calendario import es_bisiesto


def test_divisible_entre_4():
    assert es_bisiesto(2024)


def test_no_divisible():
    assert not es_bisiesto(2023)


def test_siglo_no_bisiesto():
    assert not es_bisiesto(2100)
