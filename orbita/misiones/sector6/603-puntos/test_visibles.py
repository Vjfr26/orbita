from mapa import Punto, visitados


def test_mismas_coordenadas_mismo_punto():
    assert Punto(1, 2) == Punto(1, 2)
    assert Punto(1, 2) != Punto(2, 1)


def test_quita_los_repetidos():
    ruta = [Punto(0, 0), Punto(1, 0), Punto(0, 0), Punto(1, 1), Punto(1, 0)]
    assert visitados(ruta) == [Punto(0, 0), Punto(1, 0), Punto(1, 1)]
