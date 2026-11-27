from panel import crear_botones


def test_todos_por_separado():
    nombres = [f"luz{i}" for i in range(100)]
    luces = dict.fromkeys(nombres, False)
    botones = crear_botones(luces)
    assert [botones[n]() for n in nombres] == nombres
    assert all(luces.values())


def test_el_del_medio():
    luces = {"a": False, "b": False, "c": False}
    crear_botones(luces)["b"]()
    assert luces == {"a": False, "b": True, "c": False}


def test_una_sola_luz():
    luces = {"cocina": False}
    botones = crear_botones(luces)
    assert botones["cocina"]() == "cocina" and luces["cocina"]
