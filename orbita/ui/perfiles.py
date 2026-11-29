"""Cómo es la pelea de cada sector y con qué arma dispara el robot según el rango."""
from dataclasses import dataclass

from ..progreso import RANGOS


@dataclass(frozen=True)
class Perfil:
    sector: int
    escenario: str
    pelea: str
    habilidad: str
    tam: int
    dano: int


PERFILES = {
    1: Perfil(1, "hangar", "Bichos en el hangar", "escupir", 12, 5),
    2: Perfil(2, "invernadero", "Enjambre en el invernadero", "enjambre", 14, 5),
    3: Perfil(3, "taller", "Bichos acorazados", "coraza", 16, 6),
    4: Perfil(4, "almacen", "Asedio al almacén", "saltar", 18, 6),
    5: Perfil(5, "comunicaciones", "Tiroteo en comunicaciones", "laser", 20, 7),
    6: Perfil(6, "laboratorio", "Plaga en el laboratorio", "dividir", 22, 7),
    7: Perfil(7, "cuarentena", "Mutantes en cuarentena", "mutar", 22, 8),
    8: Perfil(8, "oscuridad", "Caza a oscuras", "invisible", 24, 8),
    9: Perfil(9, "reactor", "Contrarreloj en el reactor", "rapido", 24, 9),
    10: Perfil(10, "exterior", "Batalla fuera de la estación", "mezcla", 28, 10),
}

# En la Academia los bichos son pequeños y apenas hacen daño: se aprende sin miedo al escudo
ACADEMIA = Perfil(-1, "academia", "Entrenamiento en la Academia", "escupir", 10, 2)

# Fuera de la estación cada bicho trae una habilidad distinta
MEZCLA = ["enjambre", "coraza", "saltar", "laser", "dividir", "mutar", "rapido"]

# (nombre, tipo de disparo, daño de cada proyectil, proyectiles por ráfaga): una por rango
ARMAS = [
    ("Láser", "laser", 1, 1),
    ("Doble láser", "doble", 1, 2),
    ("Ráfaga", "rafaga", 1, 3),
    ("Plasma", "plasma", 2, 1),
    ("Cohetes", "cohete", 2, 2),
    ("Rayo", "rayo", 3, 1),
    ("Tormenta orbital", "orbital", 2, 3),
]


def perfil_de(sector: int, tema: str = "", sectores=()) -> Perfil:
    """El de su sector; en práctica, el del sector de su tema."""
    if sector in PERFILES:
        return PERFILES[sector]
    if sector == ACADEMIA.sector:
        return ACADEMIA
    for s in sectores:
        if s.nombre == tema and s.numero in PERFILES:
            return PERFILES[s.numero]
    return PERFILES[1]


def nivel_de(xp: int) -> int:
    return max(i for i, (minimo, _) in enumerate(RANGOS) if xp >= minimo)


def arma_de(xp: int) -> tuple[str, str, int, int]:
    return ARMAS[min(nivel_de(xp), len(ARMAS) - 1)]
