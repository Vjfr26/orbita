edades = {"Ana": 12, "Leo": 15}
print(edades["Ana"])
edades["Mía"] = 10           # una clave nueva
edades["Leo"] = 16           # cambia la que había
print(edades)
print("Sam" in edades)
for nombre in edades:
    print(f"{nombre} tiene {edades[nombre]}")
