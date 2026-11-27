from despensa import leer_despensa


def test_viene_de_excel(tmp_path):
    ruta = tmp_path / "despensa.csv"
    ruta.write_text("producto;cantidad;precio\nazeite;2;7,45\n", encoding="utf-8-sig")
    assert leer_despensa(ruta) == [{"producto": "azeite", "cantidad": 2, "precio": 7.45}]


def test_espacios_y_filas_vacias(tmp_path):
    ruta = tmp_path / "despensa.csv"
    ruta.write_text("producto ; cantidad ; precio\n arroz ; 12 ; 1,25 \n\n;;\n", encoding="utf-8")
    assert leer_despensa(ruta) == [{"producto": "arroz", "cantidad": 12, "precio": 1.25}]


def test_solo_la_cabecera(tmp_path):
    ruta = tmp_path / "despensa.csv"
    ruta.write_text("producto;cantidad;precio\n", encoding="utf-8")
    assert leer_despensa(ruta) == []


def test_producto_con_punto_y_coma_entre_comillas(tmp_path):
    ruta = tmp_path / "despensa.csv"
    ruta.write_text('producto;cantidad;precio\n"pan; integral";4;1,10\n', encoding="utf-8")
    assert leer_despensa(ruta) == [{"producto": "pan; integral", "cantidad": 4, "precio": 1.1}]
