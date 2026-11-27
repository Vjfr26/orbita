from lector import leer_registro


def test_finales_de_windows(tmp_path):
    ruta = tmp_path / "windows.log"
    ruta.write_bytes(b"uno\r\ndos\r\n")
    assert leer_registro(ruta) == ["uno", "dos"]


def test_vacio(tmp_path):
    ruta = tmp_path / "vacio.log"
    ruta.write_bytes(b"")
    assert leer_registro(ruta) == []


def test_con_bom(tmp_path):
    ruta = tmp_path / "excel.log"
    ruta.write_bytes("Atenção\n".encode("utf-8-sig"))
    assert leer_registro(ruta) == ["Atenção"]


def test_latin1_sin_salto_final(tmp_path):
    ruta = tmp_path / "hangar.log"
    ruta.write_bytes("Ñandú en el hangar".encode("latin-1"))
    assert leer_registro(ruta) == ["Ñandú en el hangar"]
