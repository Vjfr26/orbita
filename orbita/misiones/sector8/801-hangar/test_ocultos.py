import pytest

from hangar import aparcar, dibujar, plano_vacio


def test_ocupada():
    plano = plano_vacio(2, 3)
    aparcar(plano, 1, 2, "A")
    with pytest.raises(ValueError):
        aparcar(plano, 1, 2, "B")
    assert dibujar(plano) == "...\n..A"


def test_filas_independientes():
    plano = plano_vacio(4, 4)
    assert len({id(fila) for fila in plano}) == 4


def test_dos_planos_no_se_mezclan():
    a, b = plano_vacio(2, 2), plano_vacio(2, 2)
    aparcar(a, 0, 0, "X")
    assert dibujar(b) == "..\n.."


def test_hangar_grande():
    plano = plano_vacio(20, 30)
    for i in range(20):
        aparcar(plano, i, i, chr(65 + i))
    lineas = dibujar(plano).splitlines()
    assert len(lineas) == 20
    assert all(linea.count(".") == 29 for linea in lineas)
