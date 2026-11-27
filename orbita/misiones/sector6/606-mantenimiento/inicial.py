from dataclasses import dataclass


@dataclass
class Tarea:
    descripcion: str
    prioridad: int


class Cola:
    def __init__(self):
        self.tareas = []

    def agregar(self, tarea):
        self.tareas.append(tarea)

    def siguiente(self):
        return self.tareas.pop(0)

    def __len__(self):
        return len(self.tareas)
