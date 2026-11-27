# las que sólo se tocan no se juntan
def fusionar_franjas(franjas):
    """Junta las franjas (inicio, fin) que se solapan o se tocan. Devuelve una lista nueva, ordenada."""
    resultado = []
    for inicio, fin in sorted(franjas):
        if inicio > fin:
            raise ValueError(f"franja al revés: {inicio}-{fin}")
        if resultado and inicio < resultado[-1][1]:
            resultado[-1] = (resultado[-1][0], max(resultado[-1][1], fin))
        else:
            resultado.append((inicio, fin))
    return resultado
