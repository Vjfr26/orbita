from mantenimiento import Cola, Tarea


def test_lo_urgente_primero():
    cola = Cola()
    cola.agregar(Tarea("cambiar bombilla del pasillo", 5))
    cola.agregar(Tarea("fuga de oxígeno", 1))
    assert cola.siguiente().descripcion == "fuga de oxígeno"
    assert len(cola) == 1


def test_cola_vacia():
    assert Cola().siguiente() is None
