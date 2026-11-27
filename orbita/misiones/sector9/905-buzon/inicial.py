class Buzon:
    def __init__(self):
        self.mensajes = []
        self.urgentes = 0

    def recibir(self, mensaje, urgente=False):
        if urgente:
            self.mensajes.insert(self.urgentes, mensaje)
            self.urgentes += 1
        else:
            self.mensajes.append(mensaje)

    def siguiente(self):
        if not self.mensajes:
            return None
        if self.urgentes:
            self.urgentes -= 1
        return self.mensajes.pop(0)

    def __len__(self):
        return len(self.mensajes)
