import copy

import misiones
from misiones import nueva_mision


def test_la_plantilla_no_cambia():
    antes = copy.deepcopy(misiones.PLANTILLA)
    nueva_mision("Ícaro", ["Ana"], {"agua": 5, "comida": 3})
    assert misiones.PLANTILLA == antes


def test_la_lista_original_es_independiente():
    gente = ["Ana"]
    m = nueva_mision("Ícaro", gente)
    gente.append("Intruso")
    m["tripulacion"].append("Bruno")
    assert m["tripulacion"] == ["Ana", "Bruno"]
    assert gente == ["Ana", "Intruso"]


def test_material_nuevo():
    m = nueva_mision("Ícaro", [], {"comida": 4})
    assert m["material"] == {"oxigeno": 2, "agua": 10, "comida": 4}
    assert "comida" not in nueva_mision("Dédalo", [])["material"]
