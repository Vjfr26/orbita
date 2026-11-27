from rotacion import rotar


def escribir(carpeta, nombre, texto):
    (carpeta / nombre).write_text(texto, encoding="utf-8")


def leer(carpeta, nombre):
    return (carpeta / nombre).read_text(encoding="utf-8")


def test_la_mas_vieja_se_borra(tmp_path):
    for nombre, texto in [("estacion.log", "0"), ("estacion.log.1", "1"), ("estacion.log.2", "2"), ("estacion.log.3", "3")]:
        escribir(tmp_path, nombre, texto)
    rotar(tmp_path / "estacion.log")
    assert sorted(p.name for p in tmp_path.iterdir()) == ["estacion.log.1", "estacion.log.2", "estacion.log.3"]
    assert [leer(tmp_path, f"estacion.log.{n}") for n in (1, 2, 3)] == ["0", "1", "2"]


def test_sin_registro_no_hace_nada(tmp_path):
    rotar(tmp_path / "estacion.log")
    assert list(tmp_path.iterdir()) == []


def test_una_sola_copia(tmp_path):
    escribir(tmp_path, "estacion.log", "hoy")
    escribir(tmp_path, "estacion.log.1", "ayer")
    rotar(tmp_path / "estacion.log", copias=1)
    assert sorted(p.name for p in tmp_path.iterdir()) == ["estacion.log.1"]
    assert leer(tmp_path, "estacion.log.1") == "hoy"


def test_falta_una_por_el_medio(tmp_path):
    escribir(tmp_path, "estacion.log", "hoy")
    escribir(tmp_path, "estacion.log.2", "anteayer")
    rotar(tmp_path / "estacion.log")
    assert sorted(p.name for p in tmp_path.iterdir()) == ["estacion.log.1", "estacion.log.3"]
    assert leer(tmp_path, "estacion.log.3") == "anteayer"


def test_otro_nombre_y_mas_copias(tmp_path):
    escribir(tmp_path, "radio.log", "a")
    escribir(tmp_path, "radio.log.4", "b")
    rotar(tmp_path / "radio.log", copias=5)
    assert leer(tmp_path, "radio.log.5") == "b" and leer(tmp_path, "radio.log.1") == "a"
