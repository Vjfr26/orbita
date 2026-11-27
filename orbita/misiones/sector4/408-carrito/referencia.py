import pytest

from carrito import agregar, total

PRECIOS = {"café": 1.2, "bocadillo": 3.5}


def test_agregar_un_producto():
    assert agregar({}, "café") == {"café": 1}


def test_agregar_suma_a_lo_que_habia():
    assert agregar({"café": 2}, "café", 3) == {"café": 5}


def test_agregar_no_toca_el_carrito():
    carrito = {"café": 1}
    agregar(carrito, "bocadillo")
    assert carrito == {"café": 1}


def test_agregar_cantidades_sin_sentido():
    with pytest.raises(ValueError):
        agregar({}, "café", 0)
    with pytest.raises(ValueError):
        agregar({}, "café", -2)


def test_total_con_cantidades():
    assert total({"café": 2, "bocadillo": 1}, PRECIOS) == 5.9


def test_total_vacio():
    assert total({}, PRECIOS) == 0


def test_total_sin_precio():
    with pytest.raises(KeyError):
        total({"tarta": 1}, PRECIOS)
