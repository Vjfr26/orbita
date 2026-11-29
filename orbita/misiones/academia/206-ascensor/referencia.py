planta = int(input("¿A qué planta vas? "))
if 0 <= planta <= 5:
    print(f"Vamos a la planta {planta}")
elif planta > 5:
    print("Esa planta no existe")
else:
    print("Aquí no hay sótanos")
