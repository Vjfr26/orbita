class Tanque:
    def __init__(self, capacidad):
        self.capacidad = capacidad
        self.litros = 0

    def libre(self):
        return self.capacidad - self.litros

    def llenar(self, litros):
        self.litros += litros

    def gastar(self, litros):
        self.litros -= litros
