import pytest

from creditos import Cuenta, SaldoInsuficiente


def test_ingresar_sube_el_saldo():
    c = Cuenta("Ana", 10)
    c.ingresar(5)
    assert c.saldo == 15
    assert c.movimientos == [5]


def test_ingresar_cero_o_menos():
    c = Cuenta("Ana")
    for cantidad in (0, -3):
        with pytest.raises(ValueError):
            c.ingresar(cantidad)
    assert c.saldo == 0 and c.movimientos == []


def test_retirar_todo_el_saldo():
    c = Cuenta("Ana", 20)
    c.retirar(20)
    assert c.saldo == 0
    assert c.movimientos == [-20]


def test_retirar_de_mas():
    c = Cuenta("Ana", 20)
    with pytest.raises(SaldoInsuficiente):
        c.retirar(21)
    assert c.saldo == 20


def test_saldo_inicial_negativo():
    with pytest.raises(ValueError):
        Cuenta("Ana", -1)


def test_transferir_sin_fondos_no_mueve_nada():
    a, b = Cuenta("Ana", 5), Cuenta("Bea", 0)
    with pytest.raises(SaldoInsuficiente):
        a.transferir(b, 10)
    assert (a.saldo, b.saldo) == (5, 0)


def test_transferir():
    a, b = Cuenta("Ana", 30), Cuenta("Bea", 0)
    a.transferir(b, 30)
    assert (a.saldo, b.saldo) == (0, 30)
