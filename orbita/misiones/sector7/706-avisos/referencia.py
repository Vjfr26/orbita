from avisos import avisar


class MensajeroFalso:
    def __init__(self, caidos=()):
        self.enviados = []
        self.caidos = set(caidos)

    def enviar(self, nombre, texto):
        if nombre in self.caidos:
            raise ConnectionError(nombre)
        self.enviados.append((nombre, texto))


TRIPULACION = [
    {"nombre": "Ana", "de_guardia": True},
    {"nombre": "Bruno", "de_guardia": False},
    {"nombre": "Carla", "de_guardia": True},
]


def test_aviso_normal_solo_a_los_de_guardia():
    m = MensajeroFalso()
    fallidos = avisar({"texto": "simulacro a las 10", "urgente": False}, TRIPULACION, m)
    assert m.enviados == [("Ana", "simulacro a las 10"), ("Carla", "simulacro a las 10")]
    assert fallidos == []


def test_urgente_a_todos():
    m = MensajeroFalso()
    avisar({"texto": "fuga", "urgente": True}, TRIPULACION, m)
    assert m.enviados == [("Ana", "URGENTE: fuga"), ("Bruno", "URGENTE: fuga"), ("Carla", "URGENTE: fuga")]


def test_un_fallo_no_para_a_los_demas():
    m = MensajeroFalso(caidos={"Ana"})
    fallidos = avisar({"texto": "fuga", "urgente": True}, TRIPULACION, m)
    assert fallidos == ["Ana"]
    assert [n for n, _ in m.enviados] == ["Bruno", "Carla"]
