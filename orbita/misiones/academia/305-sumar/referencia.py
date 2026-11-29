cajas = [20, 35, 15, 40]
total = 0
for peso in cajas:
    total += peso
print(f"Peso total: {total} kilos")
if total > 100:
    print("¡Demasiado peso!")
