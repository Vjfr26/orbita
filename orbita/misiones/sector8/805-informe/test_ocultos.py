from informe import resumen


def test_con_un_archivo(tmp_path):
    ruta = tmp_path / "termometro.txt"
    ruta.write_text("# sala 3\n18\n22,5\n\n20\n", encoding="utf-8")
    with open(ruta, encoding="utf-8") as f:
        assert resumen(f) == "mín 18.0 · máx 22.5 · media 20.2"


def test_con_un_iterador():
    assert resumen(iter(["5", "7"])) == "mín 5.0 · máx 7.0 · media 6.0"


def test_con_un_generador():
    assert resumen(str(v) for v in range(10)) == "mín 0.0 · máx 9.0 · media 4.5"


def test_vacio():
    assert resumen([]) == "sin lecturas"
