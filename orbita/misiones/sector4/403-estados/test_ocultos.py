import pytest

from resumen import estados_por_dia


def test_sin_eventos():
    assert estados_por_dia([]) == {}


def test_estado_desconocido():
    with pytest.raises(ValueError, match="Estado desconocido: roto"):
        estados_por_dia([{"fecha": "2026-11-27", "estado": "roto"}])


def test_dias_mezclados():
    eventos = [{"fecha": d, "estado": "fallo"} for d in ("2026-11-28", "2026-11-27", "2026-11-28")]
    assert estados_por_dia(eventos)["2026-11-28"] == {"ok": 0, "aviso": 0, "fallo": 2}


def test_los_contadores_no_se_comparten():
    eventos = [{"fecha": "2026-11-27", "estado": "ok"}, {"fecha": "2026-11-28", "estado": "aviso"}]
    resumen = estados_por_dia(eventos)
    assert resumen["2026-11-27"]["aviso"] == 0 and resumen["2026-11-28"]["ok"] == 0
