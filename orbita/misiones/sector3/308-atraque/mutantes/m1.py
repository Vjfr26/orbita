# no comprueba que las horas sean positivas
def tarifa_atraque(horas, eslora, socio=False):
    if eslora <= 0:
        raise ValueError("La eslora tiene que ser positiva")
    por_hora = 2.0 if eslora <= 10 else 3.5
    total = horas * por_hora
    if horas > 24:
        total *= 0.8
    if socio:
        total *= 0.9
    return round(total, 2)
