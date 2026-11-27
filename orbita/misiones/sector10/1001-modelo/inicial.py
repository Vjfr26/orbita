from dataclasses import dataclass


class BodegaLlena(Exception):
    pass


class PaqueteDuplicado(Exception):
    pass


@dataclass(frozen=True)
class Paquete:
    codigo: str
    peso: float
    destino: str


class Bodega:
    def __init__(self, capacidad):
        self.capacidad = capacidad
        self.paquetes = []

    def cargar(self, paquete):
        """Mete el paquete. BodegaLlena si no cabe, PaqueteDuplicado si su código ya está dentro."""
        raise NotImplementedError

    def peso_total(self):
        """Kilos que hay ahora mismo en la bodega."""
        raise NotImplementedError

    def __len__(self):
        return len(self.paquetes)
