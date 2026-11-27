from dataclasses import dataclass


class BodegaLlena(Exception):
    pass


class PaqueteDuplicado(Exception):
    pass


class PaqueteNoEncontrado(Exception):
    pass


@dataclass(frozen=True)
class Paquete:
    codigo: str
    peso: float
    destino: str

    def __post_init__(self):
        if self.peso <= 0:
            raise ValueError(f"peso imposible para {self.codigo}: {self.peso}")


class Bodega:
    def __init__(self, capacidad):
        self.capacidad = capacidad
        self.paquetes = []

    def cargar(self, paquete):
        if any(p.codigo == paquete.codigo for p in self.paquetes):
            raise PaqueteDuplicado(f"{paquete.codigo} ya está en la bodega")
        if self.peso_total() + paquete.peso > self.capacidad:
            libre = self.capacidad - self.peso_total()
            raise BodegaLlena(f"{paquete.codigo} pesa {paquete.peso} kg y sólo quedan {libre} kg")
        self.paquetes.append(paquete)

    def peso_total(self):
        return sum(p.peso for p in self.paquetes)

    def __len__(self):
        return len(self.paquetes)

    def buscar(self, codigo):
        """El paquete con ese código, o None."""
        raise NotImplementedError

    def descargar(self, codigo):
        """Saca el paquete y lo devuelve. PaqueteNoEncontrado si no está."""
        raise NotImplementedError

    def por_destino(self):
        """{destino: [códigos]}, del paquete más pesado al más ligero; a igual peso, por código."""
        raise NotImplementedError
