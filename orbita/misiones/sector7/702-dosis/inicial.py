import pytest

from dosis import clasificar_dosis


@pytest.mark.parametrize("msv, esperado", [
    (0.5, "normal"),
    (50, "restringir"),
])
def test_clasificar(msv, esperado):
    assert clasificar_dosis(msv) == esperado
