def peso_total(carga):
    if isinstance(carga, list):
        return sum(peso_total(cosa) for cosa in carga)
    return carga
