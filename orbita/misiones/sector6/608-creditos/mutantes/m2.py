# transferir ingresa antes de comprobar los fondos
class SaldoInsuficiente(Exception):
    pass


class Cuenta:
    def __init__(self, titular, saldo=0):
        if saldo < 0:
            raise ValueError("el saldo inicial no puede ser negativo")
        self.titular = titular
        self.saldo = saldo
        self.movimientos = []

    def ingresar(self, cantidad):
        if cantidad <= 0:
            raise ValueError("sólo se ingresan cantidades positivas")
        self.saldo += cantidad
        self.movimientos.append(cantidad)

    def retirar(self, cantidad):
        if cantidad <= 0:
            raise ValueError("sólo se retiran cantidades positivas")
        if cantidad > self.saldo:
            raise SaldoInsuficiente(f"{self.titular} tiene {self.saldo} y quiere {cantidad}")
        self.saldo -= cantidad
        self.movimientos.append(-cantidad)

    def transferir(self, otra, cantidad):
        otra.ingresar(cantidad)
        self.retirar(cantidad)
