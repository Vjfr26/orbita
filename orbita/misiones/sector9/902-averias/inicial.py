def mas_comunes(averias, n):
    conteo = []
    for averia in set(averias):
        conteo.append((averia, averias.count(averia)))
    conteo.sort(key=lambda par: (-par[1], par[0]))
    return [averia for averia, _ in conteo[:n]]
