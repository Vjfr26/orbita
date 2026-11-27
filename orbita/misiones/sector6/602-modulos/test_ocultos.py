from modulos import Modulo


def test_atender_por_orden():
    m = Modulo("Puente")
    m.alertar("uno")
    m.alertar("dos")
    assert m.atender() == "uno"
    assert m.atender() == "dos"
    assert m.atender() is None


def test_atender_no_toca_otros_modulos():
    a, b = Modulo("A"), Modulo("B")
    a.alertar("x")
    b.alertar("y")
    assert a.atender() == "x"
    assert b.pendientes() == 1


def test_un_modulo_nuevo_empieza_limpio():
    viejo = Modulo("Viejo")
    for i in range(5):
        viejo.alertar(f"aviso {i}")
    nuevo = Modulo("Nuevo")
    assert nuevo.pendientes() == 0
    assert nuevo.atender() is None
