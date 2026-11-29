numeros = [4, 7, 10, 3, 8]
pares = []
for n in numeros:
    if n % 2 == 0:          # % da el resto de dividir: si es 0, es par
        pares.append(n)
print(pares)
