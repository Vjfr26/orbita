import pytest

from mapa import Punto, visitados


def test_en_un_set_y_en_un_diccionario():
    assert len({Punto(3, 4), Punto(3, 4), Punto(4, 3)}) == 2
    alturas = {Punto(0, 0): 12}
    assert alturas[Punto(0, 0)] == 12


def test_se_lee_bien():
    assert repr(Punto(1, 2)) == "Punto(x=1, y=2)"


def test_no_se_cambia():
    p = Punto(5, 5)
    with pytest.raises(AttributeError):
        p.x = 6
    assert p == Punto(5, 5)


def test_ruta_larga():
    ruta = [Punto(i % 50, i % 7) for i in range(5_000)]
    distintos = visitados(ruta)
    assert len(distintos) == 350
    assert distintos[:3] == [Punto(0, 0), Punto(1, 1), Punto(2, 2)]
