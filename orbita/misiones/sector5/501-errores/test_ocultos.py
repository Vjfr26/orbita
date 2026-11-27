from registro import contar_errores


def test_registro_vacio(tmp_path):
    ruta = tmp_path / "vacio.log"
    ruta.write_text("", encoding="utf-8")
    assert contar_errores(ruta) == 0


def test_lineas_raras(tmp_path):
    ruta = tmp_path / "estacion.log"
    ruta.write_text("\n---\nERROR\n2026-11-27 09:00:00 ERROR fuga\n\n", encoding="utf-8")
    assert contar_errores(ruta) == 1


def test_muchos(tmp_path):
    ruta = tmp_path / "estacion.log"
    lineas = [f"2026-11-27 10:00:{s:02d} {'ERROR' if s % 3 == 0 else 'WARN'} sensor {s}" for s in range(60)]
    ruta.write_text("\n".join(lineas) + "\n", encoding="utf-8")
    assert contar_errores(ruta) == 20
