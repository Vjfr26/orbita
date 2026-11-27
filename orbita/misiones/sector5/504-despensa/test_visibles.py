from despensa import leer_despensa


def test_despensa_normal(tmp_path):
    ruta = tmp_path / "despensa.csv"
    ruta.write_text("producto;cantidad;precio\narroz;12;1,25\ncafé;3;4,90\n", encoding="utf-8")
    assert leer_despensa(ruta) == [
        {"producto": "arroz", "cantidad": 12, "precio": 1.25},
        {"producto": "café", "cantidad": 3, "precio": 4.9},
    ]


def test_precio_sin_decimales(tmp_path):
    ruta = tmp_path / "despensa.csv"
    ruta.write_text("producto;cantidad;precio\nsal;1;2\n", encoding="utf-8")
    assert leer_despensa(ruta) == [{"producto": "sal", "cantidad": 1, "precio": 2.0}]
