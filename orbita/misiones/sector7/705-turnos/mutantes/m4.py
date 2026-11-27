# a la hora del relevo dice 0 minutos
from datetime import datetime


def ahora():
    return datetime.now()


def turno_actual():
    hora = ahora().hour
    if 6 <= hora < 14:
        return "mañana"
    if 14 <= hora < 22:
        return "tarde"
    return "noche"


def minutos_para_el_relevo():
    momento = ahora()
    minutos = momento.hour * 60 + momento.minute
    for relevo in (6 * 60, 14 * 60, 22 * 60):
        if minutos <= relevo:
            return relevo - minutos
    return 24 * 60 + 6 * 60 - minutos
