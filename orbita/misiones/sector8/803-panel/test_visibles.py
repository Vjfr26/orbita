from panel import crear_botones


def test_cada_boton_su_luz():
    luces = {"entrada": False, "pasillo": False, "esclusa": False}
    botones = crear_botones(luces)
    assert botones["entrada"]() == "entrada"
    assert luces == {"entrada": True, "pasillo": False, "esclusa": False}
