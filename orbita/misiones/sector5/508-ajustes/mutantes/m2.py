# no admite «=» dentro del valor
def leer_ajustes(texto):
    ajustes = {}
    for numero, linea in enumerate(texto.splitlines(), start=1):
        linea = linea.strip()
        if not linea or linea.startswith("#"):
            continue
        if "=" not in linea:
            raise ValueError(f"Línea {numero}: falta el «=»")
        clave, valor = linea.split("=")
        clave, valor = clave.strip(), valor.strip()
        if valor in ("si", "no"):
            valor = valor == "si"
        elif valor.isdigit():
            valor = int(valor)
        ajustes[clave] = valor
    return ajustes
