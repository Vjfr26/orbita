# 25 justos cuenta como bajo
def nivel_bateria(porcentaje):
    if not 0 <= porcentaje <= 100:
        raise ValueError(f"porcentaje imposible: {porcentaje}")
    if porcentaje >= 60:
        return "alto"
    if porcentaje > 25:
        return "medio"
    if porcentaje > 5:
        return "bajo"
    return "crítico"
