def promedio_movil(valores, ventana):
    medias = []
    for i in range(len(valores) - ventana):
        trozo = valores[i:i + ventana]
        medias.append(round(sum(trozo) / ventana, 2))
    return medias
