combustible = 90
puerta_cerrada = True
# Despega sólo si hay 80 o más de combustible Y la puerta está cerrada
if combustible >= 80:
    print("Despegando")
else:
    print("Espera")
