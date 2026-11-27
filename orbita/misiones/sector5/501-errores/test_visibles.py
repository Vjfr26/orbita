from registro import contar_errores


def test_cuenta_los_errores(tmp_path):
    ruta = tmp_path / "estacion.log"
    ruta.write_text(
        "2026-11-27 08:00:01 INFO arranque\n"
        "2026-11-27 08:00:05 ERROR sin presión\n",
        encoding="utf-8",
    )
    assert contar_errores(ruta) == 1


def test_un_info_que_habla_de_errores(tmp_path):
    ruta = tmp_path / "estacion.log"
    ruta.write_text(
        "2026-11-27 08:00:01 ERROR bomba parada\n"
        "2026-11-27 08:01:00 INFO reintento tras ERROR\n",
        encoding="utf-8",
    )
    assert contar_errores(ruta) == 1
