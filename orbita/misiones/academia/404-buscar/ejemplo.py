def contar_positivos(numeros):
    cuantos = 0
    for n in numeros:
        if n > 0:
            cuantos += 1
    return cuantos


print(contar_positivos([3, -1, 5, 0, 2]))
print(contar_positivos([-4, -2]))
