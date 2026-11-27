# un salto de línea parte la anotación en dos
from datetime import date
from pathlib import Path


class Diario:
    def __init__(self, ruta):
        self.ruta = Path(ruta)

    def anotar(self, texto, dia=None):
        texto = texto.strip()
        if not texto:
            raise ValueError("una anotación vacía no sirve de nada")
        dia = dia or date.today()
        with open(self.ruta, "a", encoding="utf-8") as f:
            f.write(f"{dia.isoformat()}\t{texto}\n")

    def leer(self, dia=None):
        if not self.ruta.exists():
            return []
        entradas = []
        with open(self.ruta, encoding="utf-8") as f:
            for linea in f:
                fecha, texto = linea.rstrip("\n").split("\t", 1)
                if dia is None or fecha == dia.isoformat():
                    entradas.append(texto)
        return entradas
