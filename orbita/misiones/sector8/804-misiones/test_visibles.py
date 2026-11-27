from misiones import nueva_mision


def test_dos_misiones_no_se_mezclan():
    a = nueva_mision("Ícaro", ["Ana", "Bruno"])
    b = nueva_mision("Dédalo", ["Carla"])
    assert a["tripulacion"] == ["Ana", "Bruno"]
    assert b["tripulacion"] == ["Carla"]


def test_el_material_extra_es_de_esa_mision():
    a = nueva_mision("Ícaro", [], {"agua": 30})
    b = nueva_mision("Dédalo", [])
    assert a["material"]["agua"] == 40
    assert b["material"]["agua"] == 10
