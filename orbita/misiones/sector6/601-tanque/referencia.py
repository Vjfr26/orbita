class Tanque:
    def __init__(self, capacidad):
        self.capacidad = capacidad
        self.litros = 0

    def libre(self):
        return self.capacidad - self.litros

    def llenar(self, litros):
        if litros < 0:
            raise ValueError("no se puede llenar una cantidad negativa")
        cabe = min(litros, self.libre())
        self.litros += cabe
        return litros - cabe

    def gastar(self, litros):
        if litros < 0:
            raise ValueError("no se puede gastar una cantidad negativa")
        if litros > self.litros:
            raise ValueError(f"sólo quedan {self.litros} litros")
        self.litros -= litros
