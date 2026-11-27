from resumen import estados_por_dia


def test_un_dia():
    eventos = [
        {"fecha": "2026-11-27", "estado": "ok"},
        {"fecha": "2026-11-27", "estado": "ok"},
        {"fecha": "2026-11-27", "estado": "fallo"},
    ]
    assert estados_por_dia(eventos) == {"2026-11-27": {"ok": 2, "aviso": 0, "fallo": 1}}


def test_dos_dias():
    eventos = [{"fecha": "2026-11-27", "estado": "aviso"}, {"fecha": "2026-11-28", "estado": "ok"}]
    assert estados_por_dia(eventos) == {
        "2026-11-27": {"ok": 0, "aviso": 1, "fallo": 0},
        "2026-11-28": {"ok": 1, "aviso": 0, "fallo": 0},
    }
