from buscador import buscar


def test_cedilla_y_tilde():
    assert buscar(["ATENÇÃO: porta aberta"], "atencao") == ["ATENÇÃO: porta aberta"]


def test_termino_con_acento():
    assert buscar(["MODULO 3 sin luz"], "módulo") == ["MODULO 3 sin luz"]


def test_sin_resultados():
    assert buscar(["uno", "dos"], "tres") == []


def test_respeta_el_orden():
    lineas = ["fuga B", "nada", "Fuga A", "FUGA C"]
    assert buscar(lineas, "fuga") == ["fuga B", "Fuga A", "FUGA C"]
