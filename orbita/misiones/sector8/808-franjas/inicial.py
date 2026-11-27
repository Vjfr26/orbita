from franjas import fusionar_franjas


def test_dos_que_se_pisan():
    assert fusionar_franjas([(1, 4), (3, 6)]) == [(1, 6)]
