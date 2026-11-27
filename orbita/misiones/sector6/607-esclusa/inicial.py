class Esclusa:
    def __init__(self):
        self.abierta = False
        self.registro = []

    def abrir(self):
        self.abierta = True
        self.registro.append("abrir")

    def cerrar(self):
        self.abierta = False
        self.registro.append("cerrar")


def pasar_carga(esclusa, cajas):
    esclusa.abrir()
    for peso in cajas:
        if peso <= 0:
            raise ValueError(f"caja con un peso imposible: {peso}")
        esclusa.registro.append(f"caja {peso}")
    esclusa.cerrar()
