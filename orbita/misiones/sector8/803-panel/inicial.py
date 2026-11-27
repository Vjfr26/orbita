def encender(luces, nombre):
    luces[nombre] = True
    return nombre


def crear_botones(luces):
    """Un botón por luz: una función sin argumentos que enciende esa luz y devuelve su nombre."""
    botones = {}
    for nombre in luces:
        botones[nombre] = lambda: encender(luces, nombre)
    return botones
