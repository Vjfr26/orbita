"""Modo práctica: el reto del día, ejercicios generados y repasar tickets ya hechos, desde cero."""
import os
import random
import re
from dataclasses import dataclass, replace
from datetime import date
from pathlib import Path

from . import generador
from .contenido import Sector, Ticket

XP_POR_MODO = {"dia": 60, "generado": 25, "repaso": 15}
NOMBRE_MODO = {"dia": "Reto del día", "generado": "Práctica", "repaso": "Repaso"}


@dataclass(frozen=True)
class Sesion:
    ticket: Ticket
    modo: str
    tema: str
    plantilla: str = ""
    semilla: int = 0
    original: str = ""


IDENT = re.compile(r"(DIA|GEN|REP)-[0-9A-Za-z-]{1,40}")


def carpeta_generados() -> Path:
    base = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local" / "share"))
    return Path(os.environ.get("ORBITA_GENERADOS", base / "orbita" / "practica"))


def _ticket(e: generador.Ejercicio, ident: str, modo: str) -> Ticket:
    """Escribe las pruebas del ejercicio donde el motor las busca y devuelve su ticket."""
    carpeta = carpeta_generados() / ident
    carpeta.mkdir(parents=True, exist_ok=True)
    for nombre, texto in (("inicial.py", e.inicial), ("test_visibles.py", e.visibles), ("test_ocultos.py", e.ocultas)):
        ruta = carpeta / nombre
        if not ruta.is_file() or ruta.read_text(encoding="utf-8") != texto:
            ruta.write_text(texto, encoding="utf-8")
    return Ticket(id=ident, sector=0, orden=0, titulo=e.titulo, tipo=e.tipo, prioridad=NOMBRE_MODO[modo].lower(),
                  descripcion=e.descripcion, criterios=e.criterios, conceptos=e.conceptos, xp=XP_POR_MODO[modo],
                  minutos=e.minutos, archivo=e.archivo, carpeta=carpeta, pista_inicial=e.pista)


def sesion_generada(plantilla: str, semilla: int, modo: str, ident: str) -> Sesion:
    e = generador.generar(plantilla, semilla)
    return Sesion(_ticket(e, ident, modo), modo, e.tema, plantilla, semilla)


def temas_abiertos(sectores: list[Sector], abierto) -> list[str]:
    """Los temas de los sectores a los que ya se ha llegado (abierto(i) dice si el sector i está abierto)."""
    return [s.nombre for i, s in enumerate(sectores) if abierto(i)]


def reto_del_dia(hoy: date, temas: list[str], guardado: dict | None = None) -> Sesion:
    """El mismo ejercicio todo el día. Si ya se eligió hoy, se respeta aunque se abran temas nuevos."""
    ident = f"DIA-{hoy:%Y%m%d}"
    if guardado and guardado.get("plantilla") in generador.PLANTILLAS:
        return sesion_generada(guardado["plantilla"], guardado["semilla"], "dia", ident)
    candidatas = [p for p in generador.PLANTILLAS if generador._tema_de(p) in temas] or ["lecturas", "consecutivos"]
    plantilla = candidatas[hoy.toordinal() % len(candidatas)]
    return sesion_generada(plantilla, hoy.toordinal(), "dia", ident)


def nuevo_ejercicio(tema: str, azar: random.Random | None = None) -> Sesion:
    azar = azar or random.Random()
    plantilla = azar.choice(generador.plantillas_de(tema))
    semilla = azar.randrange(10_000, 100_000)
    return sesion_generada(plantilla, semilla, "generado", f"GEN-{semilla}")


def repaso(original: Ticket, tema: str, hoy: date) -> Sesion:
    ident = f"REP-{original.id.removeprefix('ORB-')}-{hoy:%m%d}"
    return Sesion(replace(original, id=ident, sector=0, prioridad="repaso", xp=XP_POR_MODO["repaso"]), "repaso", tema,
                  original=original.id)


def reabrir(ident: str, datos: dict, sectores: list[Sector]) -> Sesion | None:
    """Vuelve a montar una sesión guardada en el progreso, si todavía se puede."""
    if not IDENT.fullmatch(ident):   # el nombre acaba siendo una carpeta: nada de rutas raras
        return None
    modo = datos.get("modo")
    if modo in ("dia", "generado") and datos.get("plantilla") in generador.PLANTILLAS and isinstance(datos.get("semilla"), int):
        return sesion_generada(datos["plantilla"], datos["semilla"], modo, ident)
    if modo == "repaso":
        for s in sectores:
            for t in s.tickets:
                if t.id == datos.get("original"):
                    return Sesion(replace(t, id=ident, sector=0, prioridad="repaso", xp=XP_POR_MODO["repaso"]), "repaso", s.nombre,
                                  original=t.id)
    return None


def puntuacion(estrellas: int, segundos: float | None, minutos: int, ejecuciones: int | None) -> float:
    """De 0 a 1: las estrellas, un poco menos si costó muchas ejecuciones o se pasó de tiempo."""
    valor = estrellas / 3
    if ejecuciones is not None:
        valor *= 1.0 if ejecuciones <= 3 else (0.85 if ejecuciones <= 6 else 0.7)
    if segundos is not None and segundos > minutos * 60:
        valor *= 0.85
    return valor


def dominio(sectores: list[Sector], tickets: dict, historial: list[dict]) -> dict[str, tuple[float, int]]:
    """Para cada tema: (puntuación media de 0 a 1, cuántos ejercicios la sostienen)."""
    notas: dict[str, list[float]] = {}
    for s in sectores:
        for t in s.tickets:
            d = tickets.get(t.id, {})
            if d.get("estrellas"):
                notas.setdefault(s.nombre, []).append(puntuacion(d["estrellas"], d.get("mejor_segundos"), t.minutos, d.get("ejecuciones")))
    for h in historial:
        if h.get("modo") in XP_POR_MODO and h.get("estrellas"):
            notas.setdefault(h["tema"], []).append(puntuacion(h["estrellas"], h.get("segundos"), h.get("minutos", 10), h.get("ejecuciones")))
    return {tema: (sum(v) / len(v), len(v)) for tema, v in notas.items()}


def para_repasar(sectores: list[Sector], tickets: dict, cuantos: int = 5) -> list[tuple[Ticket, str, float]]:
    """Los tickets hechos que peor salieron: primero los de menos nota."""
    hechos = []
    for s in sectores:
        for t in s.tickets:
            d = tickets.get(t.id, {})
            if d.get("estrellas"):
                hechos.append((t, s.nombre, puntuacion(d["estrellas"], d.get("mejor_segundos"), t.minutos, d.get("ejecuciones"))))
    hechos.sort(key=lambda x: (x[2], -x[0].sector, x[0].orden))
    return hechos[:cuantos]
