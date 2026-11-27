from pathlib import Path


def rotar(ruta, copias=3):
    ruta = Path(ruta)
    for n in range(1, copias):
        vieja = Path(f"{ruta}.{n}")
        if vieja.exists():
            vieja.replace(f"{ruta}.{n + 1}")
    ruta.replace(f"{ruta}.1")
