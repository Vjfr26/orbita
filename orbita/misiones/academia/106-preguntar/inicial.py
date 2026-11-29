personas = input("¿Cuántas personas salen? ")
minutos = input("¿Cuántos minutos? ")
# Lo que llega de input() es texto: conviértelo con int() para poder multiplicar
print(f"Hacen falta {personas * minutos * 2} litros")
