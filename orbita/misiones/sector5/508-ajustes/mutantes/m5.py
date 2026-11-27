# no quita los espacios de alrededor de la clave y el valor
def leer_ajustes(texto):
    ajustes = {}
    for numero, linea in enumerate(texto.splitlines(), start=1):
        linea = linea.strip()
        if not linea or linea.startswith("#"):
            continue
        if "=" not in linea:
            raise ValueError(f"Línea {numero}: falta el «=»")
        clave, valor = linea.split("=", 1)
        if valor in ("si", "no"):
            valor = valor == "si"
        elif valor.isdigit():
            valor = int(valor)
        ajustes[clave] = valor
    return ajustes
