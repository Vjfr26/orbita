# no se salta los comentarios
def leer_ajustes(texto):
    ajustes = {}
    for numero, linea in enumerate(texto.splitlines(), start=1):
        linea = linea.strip()
        if not linea:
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
