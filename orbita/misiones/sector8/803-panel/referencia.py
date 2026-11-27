from functools import partial


def encender(luces, nombre):
    luces[nombre] = True
    return nombre


def crear_botones(luces):
    """Un botón por luz: una función sin argumentos que enciende esa luz y devuelve su nombre."""
    return {nombre: partial(encender, luces, nombre) for nombre in luces}
