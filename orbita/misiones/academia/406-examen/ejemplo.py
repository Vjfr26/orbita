notas = {"Ana": 8, "Leo": 4, "Mía": 6}
for nombre, nota in notas.items():
    if nota >= 5:
        print(f"{nombre}: aprobado")
    else:
        print(f"{nombre}: suspenso")
