CERO_ABSOLUTO = -273.15


class Termostato:
    def __init__(self, celsius):
        self.celsius = celsius

    @property
    def celsius(self):
        return self._celsius

    @celsius.setter
    def celsius(self, valor):
        if valor < CERO_ABSOLUTO:
            raise ValueError(f"{valor} °C está por debajo del cero absoluto")
        self._celsius = valor

    @property
    def fahrenheit(self):
        return self.celsius * 9 / 5 + 32

    @fahrenheit.setter
    def fahrenheit(self, valor):
        self.celsius = (valor - 32) * 5 / 9
