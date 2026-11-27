from hangar import huecos_libres


def test_filas_de_distinta_longitud():
    assert huecos_libres(["..", "#", "#.#."]) == [(0, 0), (0, 1), (2, 1), (2, 3)]


def test_mapa_vacio():
    assert huecos_libres([]) == []


def test_fila_vacia():
    assert huecos_libres(["", "."]) == [(1, 0)]


def test_todo_libre():
    assert huecos_libres(["..", ".."]) == [(0, 0), (0, 1), (1, 0), (1, 1)]
