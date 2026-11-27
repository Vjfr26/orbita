import heapq
import itertools
from dataclasses import dataclass


@dataclass
class Tarea:
    descripcion: str
    prioridad: int

    def __lt__(self, otra):
        return self.prioridad < otra.prioridad


class Cola:
    def __init__(self):
        self._monton = []
        self._turno = itertools.count()

    def agregar(self, tarea):
        heapq.heappush(self._monton, (tarea.prioridad, next(self._turno), tarea))

    def siguiente(self):
        if not self._monton:
            return None
        return heapq.heappop(self._monton)[2]

    def __len__(self):
        return len(self._monton)
