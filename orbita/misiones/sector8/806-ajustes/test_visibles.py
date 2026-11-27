from ajustes import cargar_ajustes


def test_se_aplica_lo_del_archivo(tmp_path):
    ruta = tmp_path / "ajustes.json"
    ruta.write_text('{"brillo": 40}', encoding="utf-8")
    assert cargar_ajustes(ruta) == {"brillo": 40, "idioma": "es", "alarma": True}


def test_sin_archivo(tmp_path):
    assert cargar_ajustes(tmp_path / "no-existe.json")["brillo"] == 70
