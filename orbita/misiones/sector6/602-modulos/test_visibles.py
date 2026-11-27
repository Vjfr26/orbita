from modulos import Modulo


def test_las_alertas_son_de_cada_modulo():
    lab = Modulo("Laboratorio")
    cocina = Modulo("Cocina")
    lab.alertar("fuga de nitrógeno")
    assert lab.pendientes() == 1
    assert cocina.pendientes() == 0


def test_cuenta_los_modulos_creados():
    antes = Modulo.creados
    Modulo("Hangar")
    Modulo("Enfermería")
    assert Modulo.creados == antes + 2
