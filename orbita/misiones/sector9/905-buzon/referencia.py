from collections import deque


class Buzon:
    def __init__(self):
        self.normales = deque()
        self.urgentes = deque()

    def recibir(self, mensaje, urgente=False):
        (self.urgentes if urgente else self.normales).append(mensaje)

    def siguiente(self):
        if self.urgentes:
            return self.urgentes.popleft()
        if self.normales:
            return self.normales.popleft()
        return None

    def __len__(self):
        return len(self.urgentes) + len(self.normales)
