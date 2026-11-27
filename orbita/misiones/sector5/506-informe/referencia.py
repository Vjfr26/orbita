import os
import tempfile
from pathlib import Path


def guardar_informe(ruta, lineas):
    ruta = Path(ruta)
    descriptor, temporal = tempfile.mkstemp(dir=ruta.parent, prefix=f".{ruta.name}.")
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as f:
            for linea in lineas:
                f.write(linea + "\n")
        os.replace(temporal, ruta)
    except BaseException:
        os.unlink(temporal)
        raise
