from avisos import avisar


class MensajeroFalso:
    def __init__(self, caidos=()):
        self.enviados = []
        self.caidos = set(caidos)

    def enviar(self, nombre, texto):
        if nombre in self.caidos:
            raise ConnectionError(nombre)
        self.enviados.append((nombre, texto))


def test_aviso_normal():
    m = MensajeroFalso()
    avisar({"texto": "simulacro a las 10", "urgente": False}, [{"nombre": "Ana", "de_guardia": True}], m)
    assert m.enviados == [("Ana", "simulacro a las 10")]
