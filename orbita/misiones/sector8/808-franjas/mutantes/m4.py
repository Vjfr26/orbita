# acepta franjas al revés
def fusionar_franjas(franjas):
    """Junta las franjas (inicio, fin) que se solapan o se tocan. Devuelve una lista nueva, ordenada."""
    resultado = []
    for inicio, fin in sorted(franjas):
        if resultado and inicio <= resultado[-1][1]:
            resultado[-1] = (resultado[-1][0], max(resultado[-1][1], fin))
        else:
            resultado.append((inicio, fin))
    return resultado
