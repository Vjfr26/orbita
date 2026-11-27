from rotacion import rotar


def escribir(carpeta, nombre, texto):
    (carpeta / nombre).write_text(texto, encoding="utf-8")


def leer(carpeta, nombre):
    return (carpeta / nombre).read_text(encoding="utf-8")


def test_primera_rotacion(tmp_path):
    escribir(tmp_path, "estacion.log", "hoy")
    rotar(tmp_path / "estacion.log")
    assert leer(tmp_path, "estacion.log.1") == "hoy"
    assert not (tmp_path / "estacion.log").exists()


def test_las_copias_suben_un_numero(tmp_path):
    escribir(tmp_path, "estacion.log", "hoy")
    escribir(tmp_path, "estacion.log.1", "ayer")
    escribir(tmp_path, "estacion.log.2", "anteayer")
    rotar(tmp_path / "estacion.log")
    assert [leer(tmp_path, f"estacion.log.{n}") for n in (1, 2, 3)] == ["hoy", "ayer", "anteayer"]
