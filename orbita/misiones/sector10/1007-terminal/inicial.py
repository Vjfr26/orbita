import argparse
import csv
import json
import os
import sys
from dataclasses import asdict, dataclass
from pathlib import Path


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
        self._paquetes = {}
        self._peso = 0

    @property
    def paquetes(self):
        return list(self._paquetes.values())

    def cargar(self, paquete):
        if paquete.codigo in self._paquetes:
            raise PaqueteDuplicado(f"{paquete.codigo} ya está en la bodega")
        if self._peso + paquete.peso > self.capacidad:
            libre = self.capacidad - self._peso
            raise BodegaLlena(f"{paquete.codigo} pesa {paquete.peso} kg y sólo quedan {libre} kg")
        self._paquetes[paquete.codigo] = paquete
        self._peso += paquete.peso

    def peso_total(self):
        return self._peso

    def __len__(self):
        return len(self._paquetes)

    def buscar(self, codigo):
        return self._paquetes.get(codigo)

    def descargar(self, codigo):
        paquete = self._paquetes.pop(codigo, None)
        if paquete is None:
            raise PaqueteNoEncontrado(f"{codigo} no está en la bodega")
        self._peso -= paquete.peso
        return paquete

    def por_destino(self):
        grupos = {}
        for p in sorted(self.paquetes, key=lambda p: (-p.peso, p.codigo)):
            grupos.setdefault(p.destino, []).append(p.codigo)
        return grupos

    def guardar(self, ruta):
        ruta = Path(ruta)
        datos = {"capacidad": self.capacidad, "paquetes": [asdict(p) for p in self.paquetes]}
        temporal = ruta.with_name(ruta.name + ".tmp")
        with open(temporal, "w", encoding="utf-8") as f:
            json.dump(datos, f, ensure_ascii=False, indent=2)
        os.replace(temporal, ruta)

    @classmethod
    def desde_archivo(cls, ruta):
        with open(ruta, encoding="utf-8") as f:
            datos = json.load(f)
        bodega = cls(datos["capacidad"])
        for p in datos["paquetes"]:
            bodega.cargar(Paquete(**p))
        return bodega

    def importar_csv(self, ruta):
        errores = []
        with open(ruta, encoding="utf-8-sig", newline="") as f:
            for numero, fila in enumerate(csv.DictReader(f, delimiter=";"), start=2):
                texto = (fila.get("peso") or "").strip()
                try:
                    peso = float(texto.replace(",", "."))
                except ValueError:
                    errores.append(f"línea {numero}: el peso «{texto}» no es un número")
                    continue
                try:
                    self.cargar(Paquete(fila["codigo"].strip(), peso, fila["destino"].strip()))
                except (ValueError, BodegaLlena, PaqueteDuplicado) as e:
                    errores.append(f"línea {numero}: {e}")
        return errores

    def informe(self):
        grupos = {}
        for p in self.paquetes:
            n, peso = grupos.get(p.destino, (0, 0))
            grupos[p.destino] = (n + 1, peso + p.peso)
        lineas = [f"{'DESTINO':<12}{'PAQUETES':>9}{'PESO':>11}"]
        for destino in sorted(grupos):
            n, peso = grupos[destino]
            lineas.append(f"{destino:<12}{n:>9}{peso:>11.1f}")
        ocupacion = round(100 * self.peso_total() / self.capacidad)
        lineas.append(f"{'TOTAL':<12}{len(self):>9}{self.peso_total():>11.1f}  {ocupacion}% ocupado")
        return "\n".join(lineas)


def main(argv=None):
    """bodega ARCHIVO ORDEN ...: crear, cargar, descargar, informe e importar. Devuelve el código de salida."""
    raise NotImplementedError


if __name__ == "__main__":
    sys.exit(main())
