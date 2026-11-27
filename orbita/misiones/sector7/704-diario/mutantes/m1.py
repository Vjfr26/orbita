# anotar borra lo que había
from datetime import date
from pathlib import Path


class Diario:
    def __init__(self, ruta):
        self.ruta = Path(ruta)

    def anotar(self, texto, dia=None):
        texto = " ".join(texto.split())
        if not texto:
            raise ValueError("una anotación vacía no sirve de nada")
        dia = dia or date.today()
        with open(self.ruta, "w", encoding="utf-8") as f:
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
