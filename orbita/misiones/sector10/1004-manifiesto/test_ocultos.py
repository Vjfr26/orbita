from bodega import Bodega


def escribir(tmp_path, texto):
    ruta = tmp_path / "manifiesto.csv"
    ruta.write_text(texto, encoding="utf-8-sig")
    return ruta


def test_cada_tipo_de_error(tmp_path):
    ruta = escribir(tmp_path, "codigo;peso;destino\n"
                              "A;10;Fobos\n"
                              "A;5;Marte\n"
                              "B;-2;Fobos\n"
                              "C;95;Fobos\n"
                              "D;;Fobos\n"
                              "E;90;Ío\n")
    b = Bodega(100)
    errores = b.importar_csv(ruta)
    assert [e.split(":")[0] for e in errores] == ["línea 3", "línea 4", "línea 5", "línea 6"]
    assert len(b) == 2 and b.peso_total() == 100


def test_solo_cabecera(tmp_path):
    b = Bodega(100)
    assert b.importar_csv(escribir(tmp_path, "codigo;peso;destino\n")) == []
    assert len(b) == 0


def test_espacios(tmp_path):
    b = Bodega(100)
    assert b.importar_csv(escribir(tmp_path, "codigo;peso;destino\n M-1 ; 3,25 ; Fobos \n")) == []
    assert b.buscar("M-1").destino == "Fobos"
    assert b.peso_total() == 3.25


def test_se_puede_guardar_despues(tmp_path):
    b = Bodega(100)
    b.importar_csv(escribir(tmp_path, "codigo;peso;destino\nM-1;1;Fobos\n"))
    b.guardar(tmp_path / "bodega.json")
    assert len(Bodega.desde_archivo(tmp_path / "bodega.json")) == 1
