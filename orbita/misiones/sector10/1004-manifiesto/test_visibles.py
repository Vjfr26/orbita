from bodega import Bodega


def escribir(tmp_path, texto):
    ruta = tmp_path / "manifiesto.csv"
    ruta.write_text(texto, encoding="utf-8-sig")
    return ruta


def test_manifiesto_limpio(tmp_path):
    ruta = escribir(tmp_path, "codigo;peso;destino\nM-1;12,5;Fobos\nM-2;30;Marte\n")
    b = Bodega(100)
    assert b.importar_csv(ruta) == []
    assert len(b) == 2
    assert b.buscar("M-1").peso == 12.5


def test_una_linea_mala_no_para_el_resto(tmp_path):
    ruta = escribir(tmp_path, "codigo;peso;destino\nM-1;12,5;Fobos\nM-2;mucho;Marte\nM-3;7;Ío\n")
    b = Bodega(100)
    errores = b.importar_csv(ruta)
    assert len(errores) == 1 and errores[0].startswith("línea 3")
    assert len(b) == 2
