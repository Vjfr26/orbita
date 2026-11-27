def saludo(nombre):
    nombre = nombre.strip()
    if not nombre:
        return "Hola, tripulante!"
    return f"Hola, {nombre[0].upper() + nombre[1:]}!"
