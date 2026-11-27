import pytest

from creditos import Cuenta, SaldoInsuficiente


def test_ingresar_sube_el_saldo():
    c = Cuenta("Ana", 10)
    c.ingresar(5)
    assert c.saldo == 15
