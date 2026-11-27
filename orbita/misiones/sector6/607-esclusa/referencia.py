class Esclusa:
    def __init__(self):
        self.abierta = False
        self.registro = []

    def abrir(self):
        if self.abierta:
            raise RuntimeError("la esclusa ya está abierta")
        self.abierta = True
        self.registro.append("abrir")

    def cerrar(self):
        self.abierta = False
        self.registro.append("cerrar")

    def __enter__(self):
        self.abrir()
        return self

    def __exit__(self, tipo, error, traza):
        self.cerrar()
        return False


def pasar_carga(esclusa, cajas):
    with esclusa:
        for peso in cajas:
            if peso <= 0:
                raise ValueError(f"caja con un peso imposible: {peso}")
            esclusa.registro.append(f"caja {peso}")
