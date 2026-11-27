from informe import resumen


def test_lecturas_normales():
    assert resumen(["20.5", "21", "# calibrando", "19,5"]) == "mín 19.5 · máx 21.0 · media 20.3"


def test_sin_lecturas():
    assert resumen(["# apagado", "  "]) == "sin lecturas"
