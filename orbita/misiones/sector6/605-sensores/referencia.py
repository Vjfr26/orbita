class Sensor:
    def __init__(self, nombre, minimo, maximo):
        self.nombre = nombre
        self.minimo = minimo
        self.maximo = maximo
        self.lecturas = []

    def registrar(self, valor):
        self.lecturas.append(valor)

    def en_alarma(self):
        if not self.lecturas:
            return False
        return not self.minimo <= self.lecturas[-1] <= self.maximo

    def describir(self):
        valor = self.lecturas[-1] if self.lecturas else "—"
        return f"{self.nombre}: {valor}"


class SensorPresion(Sensor):
    def __init__(self, nombre):
        super().__init__(nombre, 95, 105)
        self.unidad = "kPa"

    def describir(self):
        texto = super().describir()
        return f"{texto} {self.unidad}" if self.lecturas else texto


class SensorRadiacion(Sensor):
    def __init__(self, nombre, maximo):
        super().__init__(nombre, 0, maximo)

    def en_alarma(self):
        ultimas = self.lecturas[-3:]
        if not ultimas:
            return False
        return sum(ultimas) / len(ultimas) > self.maximo
