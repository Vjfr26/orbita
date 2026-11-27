class Modulo:
    creados = 0

    def __init__(self, nombre):
        self.nombre = nombre
        self.alertas = []
        Modulo.creados += 1

    def alertar(self, texto):
        self.alertas.append(texto)

    def pendientes(self):
        return len(self.alertas)

    def atender(self):
        return self.alertas.pop(0) if self.alertas else None
