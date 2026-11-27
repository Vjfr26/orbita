from lector import leer_registro


def test_utf8(tmp_path):
    ruta = tmp_path / "nuevo.log"
    ruta.write_bytes("Presión correcta\nTodo en orden\n".encode("utf-8"))
    assert leer_registro(ruta) == ["Presión correcta", "Todo en orden"]


def test_latin1(tmp_path):
    ruta = tmp_path / "hangar.log"
    ruta.write_bytes("Presión baja\nComprobación hecha\n".encode("latin-1"))
    assert leer_registro(ruta) == ["Presión baja", "Comprobación hecha"]
