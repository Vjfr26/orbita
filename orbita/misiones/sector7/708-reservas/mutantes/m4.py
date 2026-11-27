# el límite mira el número de semana sin el año
HORAS = range(7, 22)
MAXIMO_SEMANAL = 3


class ReservaInvalida(Exception):
    pass


class Agenda:
    def __init__(self):
        self.reservas = {}

    def reservar(self, dia, hora, persona):
        if hora not in HORAS:
            raise ReservaInvalida(f"la cápsula abre de {HORAS.start} a {HORAS.stop}")
        if (dia, hora) in self.reservas:
            raise ReservaInvalida(f"{dia} a las {hora} ya es de {self.reservas[(dia, hora)]}")
        semana = dia.isocalendar()[1]
        suyas = [d for (d, h), p in self.reservas.items() if p == persona and d.isocalendar()[1] == semana]
        if len(suyas) >= MAXIMO_SEMANAL:
            raise ReservaInvalida(f"{persona} ya tiene {MAXIMO_SEMANAL} reservas esa semana")
        self.reservas[(dia, hora)] = persona

    def cancelar(self, dia, hora, persona):
        if self.reservas.get((dia, hora)) != persona:
            raise ReservaInvalida("sólo puede cancelar quien reservó")
        del self.reservas[(dia, hora)]

    def libres(self, dia):
        return [h for h in HORAS if (dia, h) not in self.reservas]
