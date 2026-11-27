import pytest

from dosis import clasificar_dosis


@pytest.mark.parametrize("msv, esperado", [
    (0, "normal"),
    (0.99, "normal"),
    (1, "vigilar"),
    (19.9, "vigilar"),
    (20, "restringir"),
    (99.9, "restringir"),
    (100, "evacuar"),
    (250, "evacuar"),
])
def test_clasificar(msv, esperado):
    assert clasificar_dosis(msv) == esperado


def test_negativa():
    with pytest.raises(ValueError):
        clasificar_dosis(-0.1)
