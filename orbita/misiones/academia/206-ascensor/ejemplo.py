temperatura = int(input("¿Temperatura? "))
if 18 <= temperatura <= 24:
    print("Agradable")
elif temperatura > 24:
    print("Hace calor")
else:
    print("Hace frío")
