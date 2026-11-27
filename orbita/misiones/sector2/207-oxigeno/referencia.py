LIMITE = 365


def dias_de_oxigeno(reserva, consumo, cada=0, recarga=0):
    dias = 0
    while reserva >= consumo and dias < LIMITE:
        reserva -= consumo
        dias += 1
        if cada and dias % cada == 0:
            reserva += recarga
    return dias
