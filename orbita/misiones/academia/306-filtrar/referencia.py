lecturas = [22, 35, 31, 18, 40, 29]
altas = []
for valor in lecturas:
    if valor > 30:
        altas.append(valor)
print(altas)
print(f"Hay {len(altas)} lecturas altas")
