import pytest

from esclusa import Esclusa, pasar_carga


def test_el_error_no_se_pierde():
    e = Esclusa()
    with pytest.raises(KeyError):
        with e:
            {}["nada"]
    assert not e.abierta


def test_with_devuelve_la_esclusa():
    e = Esclusa()
    with e as dentro:
        assert dentro is e


def test_no_se_abre_dos_veces():
    e = Esclusa()
    e.abrir()
    with pytest.raises(RuntimeError):
        e.abrir()


def test_carga_normal():
    e = Esclusa()
    pasar_carga(e, [3, 4])
    assert e.registro == ["abrir", "caja 3", "caja 4", "cerrar"]
    pasar_carga(e, [])
    assert e.registro[-2:] == ["abrir", "cerrar"]
