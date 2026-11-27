# cuenta las líneas desde 0 en los errores
def leer_ajustes(texto):
    ajustes = {}
    for numero, linea in enumerate(texto.splitlines()):
        linea = linea.strip()
        if not linea or linea.startswith("#"):
            continue
        if "=" not in linea:
            raise ValueError(f"Línea {numero}: falta el «=»")
        clave, valor = linea.split("=", 1)
        clave, valor = clave.strip(), valor.strip()
        if valor in ("si", "no"):
            valor = valor == "si"
        elif valor.isdigit():
            valor = int(valor)
        ajustes[clave] = valor
    return ajustes
