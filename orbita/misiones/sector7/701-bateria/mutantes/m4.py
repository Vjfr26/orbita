# acepta un 150 %
def nivel_bateria(porcentaje):
    if porcentaje >= 60:
        return "alto"
    if porcentaje >= 25:
        return "medio"
    if porcentaje > 5:
        return "bajo"
    return "crítico"
