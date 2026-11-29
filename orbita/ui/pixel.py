"""Pixel art de Órbita: paleta, fuentes, el robot, los monstruos y la sala.

Todo se dibuja a baja resolución y se amplía sin suavizar, para que tenga el mismo grano.
"""
import math
import random
import zlib
from functools import cache
from pathlib import Path

import pygame

FUENTES = Path(__file__).parent.parent / "recursos" / "fuentes"

# Paleta Sweetie 16
K, PURPURA, ROJO, NARANJA, AMARILLO, LIMA, VERDE, VERDEAZUL = (26, 28, 44), (93, 39, 93), (177, 62, 83), (239, 125, 87), (255, 205, 117), (167, 240, 112), (56, 183, 100), (37, 113, 121)
MARINO, AZUL, CELESTE, AGUA, BLANCO, PLATA, GRIS, GRAFITO = (41, 54, 111), (59, 93, 201), (65, 166, 246), (115, 239, 247), (244, 244, 244), (148, 176, 194), (86, 108, 134), (51, 60, 87)

RAMPAS = {
    "fuego": [AMARILLO, NARANJA, ROJO, PURPURA],
    "musgo": [LIMA, VERDE, VERDEAZUL, MARINO],
    "hielo": [AGUA, CELESTE, AZUL, MARINO],
    "ciruela": [NARANJA, ROJO, PURPURA, K],
    "acero": [BLANCO, PLATA, GRIS, GRAFITO],
    "pantano": [AMARILLO, LIMA, VERDE, VERDEAZUL],
}

ESCALA = 4


@cache
def letra(tamano: int, tipo: str = "pixel") -> pygame.font.Font:
    """titulo: Silkscreen (marcadores y titulares, en mayúsculas); pixel y consola: VT323."""
    archivo = {"titulo": "SilkscreenBold.ttf", "pixel": "VT323.ttf", "consola": "VT323.ttf"}[tipo]
    try:
        return pygame.font.Font(FUENTES / archivo, tamano)
    except (OSError, pygame.error):
        return pygame.font.SysFont("dejavusansmono", tamano)


def mezclar(a: tuple, b: tuple, t: float) -> tuple:
    return tuple(int(x + (y - x) * t) for x, y in zip(a, b))


class BotonPixel:
    """Botón grueso con sombra, como los de una recreativa."""

    def __init__(self, texto: str, rect: pygame.Rect, accion, color: tuple = AZUL, tamano: int = 22) -> None:
        self.texto, self.rect, self.accion, self.color, self.tamano = texto, rect, accion, color, tamano
        self.activo = True
        self.encima = False

    def evento(self, e: pygame.event.Event, sonidos=None) -> bool:
        if e.type == pygame.MOUSEMOTION:
            self.encima = self.rect.collidepoint(e.pos)
        if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1 and self.activo and self.rect.collidepoint(e.pos):
            if sonidos:
                sonidos.sonar("clic")
            self.accion()
            return True
        return False

    def dibujar(self, s: pygame.Surface) -> None:
        r = self.rect
        color = self.color if self.activo else GRAFITO
        base = mezclar(color, BLANCO, 0.18) if self.encima and self.activo else color
        hundido = 2 if self.encima and self.activo and pygame.mouse.get_pressed()[0] else 0
        pygame.draw.rect(s, K, r.inflate(4, 4))
        pygame.draw.rect(s, mezclar(color, K, 0.5), r)
        cara = pygame.Rect(r.x, r.y + hundido, r.w, r.h - 4)
        pygame.draw.rect(s, base, cara)
        pygame.draw.line(s, mezclar(base, BLANCO, 0.4), cara.topleft, (cara.right - 1, cara.y), 2)
        texto_con_sombra(s, self.texto, letra(self.tamano), BLANCO if self.activo else PLATA, cara.center, centro=True)


def ampliar(superficie: pygame.Surface, factor: int = ESCALA) -> pygame.Surface:
    return pygame.transform.scale(superficie, (superficie.get_width() * factor, superficie.get_height() * factor))


def texto_con_sombra(s: pygame.Surface, texto: str, fuente: pygame.font.Font, color: tuple, pos: tuple[int, int],
                     sombra: tuple = K, desplazamiento: int = 2, centro: bool = False) -> pygame.Rect:
    img = fuente.render(texto, False, color)
    rect = img.get_rect(center=pos) if centro else img.get_rect(topleft=pos)
    s.blit(fuente.render(texto, False, sombra), rect.move(desplazamiento, desplazamiento))
    s.blit(img, rect)
    return rect


def marco(s: pygame.Surface, rect: pygame.Rect, fondo: tuple = (22, 26, 44), borde: tuple = GRIS, luz: tuple = PLATA) -> None:
    """Un panel con borde de dos tonos y esquinas recortadas, como los de una consola antigua."""
    pygame.draw.rect(s, K, rect.inflate(4, 4))
    pygame.draw.rect(s, fondo, rect)
    pygame.draw.rect(s, borde, rect, 2)
    pygame.draw.line(s, luz, (rect.x + 2, rect.y + 2), (rect.right - 4, rect.y + 2), 2)
    for x, y in ((rect.x - 2, rect.y - 2), (rect.right, rect.y - 2), (rect.x - 2, rect.bottom), (rect.right, rect.bottom)):
        pygame.draw.rect(s, K, (x, y, 2, 2))


# El robot: 20×20, mirando a la derecha

def robot(estado: str = "quieto", t: float = 0.0) -> pygame.Surface:
    s = pygame.Surface((20, 20), pygame.SRCALPHA)
    paso = int(t * 8) % 2 if estado == "andar" else 0
    retroceso = 1 if estado == "disparo" else 0
    golpe = estado == "golpe"
    cuerpo, luz, sombra = (PLATA, BLANCO, GRIS) if not golpe else (NARANJA, AMARILLO, ROJO)
    # antena
    pygame.draw.line(s, K, (7, 1), (7, 4))
    s.set_at((7, 0), AMARILLO if int(t * 2) % 2 == 0 else NARANJA)
    s.set_at((6, 0), K)
    s.set_at((8, 0), K)
    # cabeza
    pygame.draw.rect(s, K, (2 - retroceso, 3, 14, 9), border_radius=2)
    pygame.draw.rect(s, cuerpo, (3 - retroceso, 4, 12, 7), border_radius=1)
    pygame.draw.line(s, luz, (4 - retroceso, 4), (13 - retroceso, 4))
    pygame.draw.line(s, sombra, (3 - retroceso, 10), (14 - retroceso, 10))
    # visor
    pygame.draw.rect(s, K, (8 - retroceso, 5, 7, 4))
    pygame.draw.rect(s, MARINO, (9 - retroceso, 6, 5, 2))
    ojo = AGUA if not golpe else BLANCO
    parpadeo = (t % 3.2) < 0.12 and estado == "quieto"
    if not parpadeo:
        s.set_at((11 - retroceso, 6), ojo)
        s.set_at((13 - retroceso, 6), ojo)
        s.set_at((11 - retroceso, 7), CELESTE)
        s.set_at((13 - retroceso, 7), CELESTE)
    # cuerpo
    pygame.draw.rect(s, K, (4 - retroceso, 11, 10, 6), border_radius=1)
    pygame.draw.rect(s, sombra, (5 - retroceso, 12, 8, 4))
    pygame.draw.line(s, cuerpo, (5 - retroceso, 12), (12 - retroceso, 12))
    s.set_at((8 - retroceso, 14), CELESTE if int(t * 3) % 2 else AGUA)
    # cañón
    pygame.draw.rect(s, K, (11 - retroceso, 12, 8, 4))
    pygame.draw.rect(s, GRAFITO, (12 - retroceso, 13, 6, 2))
    s.set_at((17 - retroceso, 13), AGUA)
    if estado == "disparo":
        for x, y, c in ((18, 13, BLANCO), (19, 13, AMARILLO), (18, 12, AMARILLO), (18, 14, AMARILLO)):
            s.set_at((x, y), c)
    # piernas
    for i, x in enumerate((6, 10)):
        alto = 3 - (paso if i == 0 else 1 - paso) if estado == "andar" else 3
        pygame.draw.rect(s, K, (x - 1 - retroceso, 16, 4, alto + 1))
        pygame.draw.rect(s, GRAFITO, (x - retroceso, 16, 2, alto))
    return s


# Monstruos: cada prueba tiene el suyo, generado con su nombre como semilla

ESPECIES = {
    # media plantilla de 6 columnas (se refleja): # cuerpo, ? cuerpo o hueco, o ojo, A pata en un fotograma, B en el otro
    "escarabajo": [
        "..?...",
        "...?..",
        "....##",
        "..####",
        ".#####",
        ".##o##",
        "######",
        "?#####",
        ".#####",
        "..####",
        ".A.B..",
        "A..B..",
    ],
    "babosa": [
        "......",
        "...?##",
        "..####",
        ".#####",
        ".#o###",
        "?#####",
        "######",
        "######",
        "######",
        "?#####",
        "A#B#A#",
        "B.A.B.",
    ],
    "arana": [
        "......",
        "......",
        "....##",
        "...###",
        "A.####",
        "BA#o##",
        ".B####",
        "A.####",
        "BA.###",
        ".B..##",
        "A...?.",
        "B.....",
    ],
    "ojo": [
        "..A...",
        "...A.?",
        "..####",
        ".#####",
        "?##o##",
        "######",
        "######",
        "?#####",
        ".#####",
        "..####",
        "...B..",
        "..B...",
    ],
}


def _semilla(nombre: str) -> int:
    return zlib.crc32(nombre.encode("utf-8"))


def especie_de(nombre: str) -> str:
    return list(ESPECIES)[_semilla(nombre) % len(ESPECIES)]


@cache
def monstruo(nombre: str, fotograma: int = 0, sombra: bool = False, tam: int = 12, coraza: bool = False, forma: int = 0) -> pygame.Surface:
    """Un bicho de tam×tam más el borde, siempre igual para el mismo nombre (y forma, para los mutantes)."""
    clave = nombre if not forma else f"{nombre}#{forma}"
    azar = random.Random(_semilla(clave))
    plantilla = ESPECIES[especie_de(clave)]
    colores = RAMPAS[azar.choice(list(RAMPAS))]
    huecos = {(x, y): azar.random() < 0.5 for y in range(12) for x in range(6)}
    dientes = azar.random() < 0.6
    mitad = tam // 2
    celdas: dict[tuple[int, int], str] = {}
    for y in range(tam):
        ty = min(11, y * 12 // tam)
        for x in range(mitad):
            tx = min(5, x * 6 // mitad)
            c = plantilla[ty][tx]
            tipo = None
            if c == "#" or (c == "?" and huecos[(tx, ty)]):
                tipo = "cuerpo"
            elif c == "o":
                tipo = "ojo"
            elif (c == "A" and fotograma == 0) or (c == "B" and fotograma == 1):
                tipo = "pata"
            if tipo:
                celdas[(x, y)] = tipo
                celdas[(tam - 1 - x, y)] = tipo
    ojos = [(x, y) for (x, y), tipo in celdas.items() if tipo == "ojo" and x < mitad]
    pupilas: set[tuple[int, int]] = set()
    boca: dict[tuple[int, int], tuple] = {}
    if ojos:
        x0, x1 = min(x for x, _ in ojos), max(x for x, _ in ojos)
        y0, y1 = min(y for _, y in ojos), max(y for _, y in ojos)
        lado = 1 if x1 - x0 < 2 else 2
        for dx in range(lado):
            for dy in range(lado):
                pupilas.add((x0 + dx, y1 - dy))
                pupilas.add((tam - 1 - x1 + dx, y1 - dy))
        if tam >= 16:
            fila = y1 + max(2, tam // 8)
            ancho = max(2, tam // 6)
            for x in range(mitad - ancho, mitad + ancho):
                if celdas.get((x, fila)) == "cuerpo":
                    boca[(x, fila)] = BLANCO if dientes and (x - mitad) % 2 == 0 else K
                if tam >= 20 and celdas.get((x, fila + 1)) == "cuerpo" and abs(x - mitad + 0.5) < ancho - 1:
                    boca[(x, fila + 1)] = K
    s = pygame.Surface((tam + 2, tam + 2), pygame.SRCALPHA)
    ruido = random.Random(_semilla(clave) + 7)
    for (x, y), tipo in celdas.items():
        if (x, y) in boca and not sombra:
            color = boca[(x, y)]
        elif tipo == "cuerpo":
            nivel = min(3, max(0, y * 4 // tam + (1 if ruido.random() < 0.15 else 0)))
            color = GRAFITO if sombra else colores[nivel]
            if not sombra and (x, y - 1) not in celdas:
                color = colores[max(0, nivel - 1)]
            if not sombra and tam >= 16 and ruido.random() < 0.05:
                color = colores[0]
            if coraza and not sombra and y < tam * 0.45:
                color = BLANCO if (x, y - 1) not in celdas else (GRIS if y > tam * 0.36 else PLATA)
                if x % 4 == 1 and y % 4 == 1:
                    color = GRAFITO
        elif tipo == "pata":
            color = K if sombra else colores[3]
        else:
            color = ROJO if sombra else BLANCO
            if (x, y) in pupilas:
                color = NARANJA if sombra else K
        s.set_at((x + 1, y + 1), color)
    borde = pygame.Surface((tam + 2, tam + 2), pygame.SRCALPHA)
    lleno = pygame.mask.from_surface(s)
    for y in range(tam + 2):
        for x in range(tam + 2):
            if lleno.get_at((x, y)):
                continue
            if any(0 <= x + dx < tam + 2 and 0 <= y + dy < tam + 2 and lleno.get_at((x + dx, y + dy)) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                borde.set_at((x, y), K)
    borde.blit(s, (0, 0))
    return borde


def rampa_de(nombre: str) -> list[tuple]:
    azar = random.Random(_semilla(nombre))
    return RAMPAS[azar.choice(list(RAMPAS))]


# La sala

ANCHO_SALA, ALTO_SALA = 320, 72
SUELO = 60


ESCENARIOS = ["hangar", "invernadero", "taller", "almacen", "comunicaciones", "laboratorio", "cuarentena", "oscuridad", "reactor", "exterior"]
PARED = {
    "hangar": (GRAFITO, MARINO), "invernadero": ((38, 70, 72), VERDEAZUL), "taller": ((70, 44, 60), PURPURA),
    "almacen": ((64, 58, 70), GRAFITO), "comunicaciones": ((30, 40, 82), MARINO), "laboratorio": ((44, 66, 104), AZUL),
    "cuarentena": ((60, 34, 52), PURPURA), "oscuridad": ((30, 32, 48), K), "reactor": ((48, 22, 40), PURPURA),
    "exterior": ((12, 14, 30), K), "academia": ((46, 66, 92), (34, 50, 74)),
}


def _ventana(s: pygame.Surface, rect: pygame.Rect, marcos: int = 3) -> None:
    pygame.draw.rect(s, K, rect.inflate(6, 6))
    pygame.draw.rect(s, GRIS, rect.inflate(4, 4))
    pygame.draw.rect(s, K, rect)
    for i in range(1, marcos):
        x = rect.x + rect.w * i // marcos
        pygame.draw.rect(s, GRIS, (x - 1, rect.y, 2, rect.h))


def _suelo(s: pygame.Surface, base: tuple = GRIS, luz: tuple = PLATA, juntas: tuple = GRAFITO) -> None:
    pygame.draw.rect(s, K, (0, 50, ANCHO_SALA, 2))
    pygame.draw.rect(s, base, (0, 52, ANCHO_SALA, ALTO_SALA - 52))
    pygame.draw.line(s, luz, (0, 52), (ANCHO_SALA, 52))
    for x in range(0, ANCHO_SALA + 8, 24):
        pygame.draw.line(s, juntas, (x, 53), (x - 6, ALTO_SALA))
    pygame.draw.line(s, juntas, (0, 63), (ANCHO_SALA, 63))


def _techo(s: pygame.Surface, color: tuple = GRIS, luz: tuple = PLATA) -> None:
    pygame.draw.rect(s, K, (0, 0, ANCHO_SALA, 6))
    pygame.draw.rect(s, color, (0, 1, ANCHO_SALA, 3))
    pygame.draw.line(s, luz, (0, 1), (ANCHO_SALA, 1))
    for x in range(10, ANCHO_SALA, 46):
        pygame.draw.rect(s, K, (x, 0, 4, 6))


def _paneles(s: pygame.Surface, junta: tuple) -> None:
    for x in range(0, ANCHO_SALA, 32):
        pygame.draw.line(s, junta, (x, 6), (x, 50))
        for y in (9, 47):
            s.set_at((x + 3, y), mezclar(junta, BLANCO, 0.3))
            s.set_at((x + 28, y), mezclar(junta, BLANCO, 0.3))


def _caja(s: pygame.Surface, x: int, y: int, w: int, h: int, color: tuple) -> None:
    pygame.draw.rect(s, K, (x - 1, y - 1, w + 2, h + 2))
    pygame.draw.rect(s, color, (x, y, w, h))
    pygame.draw.line(s, mezclar(color, BLANCO, 0.35), (x, y), (x + w - 1, y))
    pygame.draw.line(s, mezclar(color, K, 0.4), (x, y), (x + w - 1, y + h - 1))
    pygame.draw.line(s, mezclar(color, K, 0.4), (x + w - 1, y), (x, y + h - 1))


@cache
def _fondo_fijo(escenario: str = "hangar") -> pygame.Surface:
    s = pygame.Surface((ANCHO_SALA, ALTO_SALA))
    pared, junta = PARED[escenario]
    s.fill(pared)
    azar = random.Random(escenario)
    if escenario == "exterior":
        pygame.draw.rect(s, GRAFITO, (0, 56, ANCHO_SALA, ALTO_SALA - 56))
        pygame.draw.line(s, GRIS, (0, 56), (ANCHO_SALA, 56))
        for x in range(0, ANCHO_SALA, 20):
            pygame.draw.line(s, K, (x, 57), (x, ALTO_SALA))
            s.set_at((x + 3, 59), GRIS)
        for x in (40, 150, 260):
            pygame.draw.line(s, GRIS, (x, 56), (x, 44))
            pygame.draw.rect(s, PLATA, (x - 3, 42, 7, 2))
        return s
    _paneles(s, junta)
    _techo(s)
    if escenario in ("hangar", "comunicaciones", "invernadero", "laboratorio"):
        _ventana(s, pygame.Rect(55, 12, 210, 24))
    if escenario == "invernadero":
        for x in range(4, ANCHO_SALA, 22):
            _caja(s, x, 42, 14, 7, NARANJA)
            for k in range(5):
                hx = x + 1 + azar.randrange(12)
                alto = azar.randrange(3, 9)
                pygame.draw.line(s, VERDE if k % 2 else LIMA, (hx, 41), (hx + azar.choice((-1, 0, 1)), 41 - alto))
        for x in range(0, ANCHO_SALA, 40):
            pygame.draw.rect(s, PURPURA, (x + 12, 6, 16, 2))
    elif escenario == "taller":
        pygame.draw.rect(s, K, (20, 12, 90, 30))
        pygame.draw.rect(s, (110, 70, 60), (21, 13, 88, 28))
        for x, y, r in ((40, 24, 7), (60, 30, 5), (88, 22, 8)):
            pygame.draw.circle(s, K, (x, y), r + 1)
            pygame.draw.circle(s, PLATA, (x, y), r)
            pygame.draw.circle(s, GRIS, (x, y), r - 2)
            pygame.draw.circle(s, K, (x, y), 1)
        for x in range(130, 300, 14):
            pygame.draw.line(s, PLATA, (x, 14), (x, 22))
            pygame.draw.rect(s, GRIS, (x - 2, 22, 5, 4))
        _caja(s, 200, 34, 80, 10, (110, 70, 60))
    elif escenario == "almacen":
        for x in range(0, ANCHO_SALA, 34):
            for fila in range(azar.randrange(1, 4)):
                color = azar.choice((NARANJA, AMARILLO, (180, 120, 70)))
                _caja(s, x + 3, 40 - fila * 11, 28, 10, color)
                pygame.draw.line(s, K, (x + 4, 45 - fila * 11), (x + 30, 45 - fila * 11))
        pygame.draw.line(s, PLATA, (0, 18), (ANCHO_SALA, 18))
    elif escenario == "comunicaciones":
        for x in (10, 274):
            pygame.draw.rect(s, K, (x, 14, 36, 26))
            pygame.draw.rect(s, (10, 30, 30), (x + 2, 16, 32, 22))
    elif escenario == "laboratorio":
        for x in range(6, ANCHO_SALA, 70):
            pygame.draw.rect(s, K, (x, 38, 30, 2))
            for k in range(4):
                pygame.draw.rect(s, K, (x + 2 + k * 7, 32, 5, 6))
                pygame.draw.rect(s, azar.choice((LIMA, AGUA, NARANJA)), (x + 3 + k * 7, 34, 3, 3))
    elif escenario == "cuarentena":
        for x in range(8, ANCHO_SALA, 78):
            pygame.draw.rect(s, K, (x, 10, 60, 36))
            pygame.draw.rect(s, (40, 20, 40), (x + 2, 12, 56, 32))
            for k in range(3):
                pygame.draw.line(s, (90, 50, 90), (x + 6 + k * 18, 13), (x + 2 + k * 18, 43))
        for x in range(0, ANCHO_SALA, 8):
            pygame.draw.polygon(s, ROJO, [(x, 46), (x + 4, 46), (x + 1, 50), (x - 3, 50)])
    elif escenario == "oscuridad":
        for x in range(0, ANCHO_SALA, 50):
            pygame.draw.rect(s, K, (x + 10, 10, 6, 40))
            pygame.draw.rect(s, GRAFITO, (x + 11, 10, 4, 40))
        pygame.draw.line(s, GRIS, (0, 30), (ANCHO_SALA, 30), 2)
    elif escenario == "academia":
        # La pizarra, con código escrito a tiza
        pygame.draw.rect(s, K, (79, 8, 162, 34))
        pygame.draw.rect(s, (120, 80, 60), (80, 9, 160, 32))
        pygame.draw.rect(s, (30, 64, 52), (83, 12, 154, 26))
        for fila, trozos in enumerate(((5, 1, 6, 1, 4), (3, 1, 9, 2), (5, 1, 4, 1, 7, 1, 3))):
            x = 90 + (8 if fila == 1 else 0)
            for k, largo in enumerate(trozos):
                if k % 2 == 0:
                    pygame.draw.line(s, (220, 228, 220) if fila != 1 else AGUA, (x, 17 + fila * 7), (x + largo * 3, 17 + fila * 7))
                x += largo * 3 + 2
        pygame.draw.rect(s, (90, 60, 46), (90, 41, 140, 2))
        pygame.draw.line(s, BLANCO, (100, 40), (104, 40))
        # Carteles a la izquierda y dianas de práctica a la derecha
        for x, color in ((14, CELESTE), (42, LIMA)):
            pygame.draw.rect(s, K, (x - 1, 12, 20, 24))
            pygame.draw.rect(s, (230, 226, 210), (x, 13, 18, 22))
            pygame.draw.rect(s, color, (x + 3, 16, 12, 6))
            for k in range(3):
                pygame.draw.line(s, GRIS, (x + 3, 26 + k * 3), (x + 14 - k * 2, 26 + k * 3))
        for x in (262, 296):
            pygame.draw.line(s, GRAFITO, (x, 30), (x, 50), 2)
            for r, color in ((9, K), (8, BLANCO), (6, ROJO), (4, BLANCO), (2, ROJO)):
                pygame.draw.circle(s, color, (x, 24), r)
    elif escenario == "reactor":
        for x in range(0, ANCHO_SALA, 26):
            pygame.draw.rect(s, K, (x + 4, 40, 12, 10))
            for k in range(3):
                pygame.draw.line(s, GRAFITO, (x + 6, 42 + k * 3), (x + 13, 42 + k * 3))
    if escenario in ("hangar", "comunicaciones", "laboratorio", "almacen", "taller"):
        for x in range(0, ANCHO_SALA, 8):
            pygame.draw.polygon(s, AMARILLO, [(x, 44), (x + 4, 44), (x + 1, 48), (x - 3, 48)])
        pygame.draw.line(s, K, (0, 43), (ANCHO_SALA, 43))
        pygame.draw.line(s, K, (0, 48), (ANCHO_SALA, 48))
    suelo = {"invernadero": ((70, 90, 80), (110, 140, 120), (40, 60, 56)), "reactor": ((80, 50, 60), (120, 80, 80), PURPURA),
             "oscuridad": (GRAFITO, GRIS, K), "cuarentena": (GRIS, PLATA, PURPURA)}.get(escenario, (GRIS, PLATA, GRAFITO))
    _suelo(s, *suelo)
    return s


_ESTRELLAS = [(random.Random(i).randrange(320), random.Random(i * 7).randrange(56), random.Random(i * 13).random()) for i in range(120)]


def _espacio(s: pygame.Surface, ventana: pygame.Rect, t: float, planeta: bool = True) -> None:
    s.set_clip(ventana)
    s.fill((12, 14, 30), ventana)
    for x, y, p in _ESTRELLAS:
        if y >= ventana.h:
            continue
        px_ = ventana.x + (x - t * (2 + 6 * p)) % ventana.w
        brillo = BLANCO if (t * 2 + p * 10) % 3 < 2.6 else PLATA
        s.set_at((int(px_), ventana.y + y), brillo if p > 0.5 else GRIS)
    if planeta:
        centro = (ventana.x + int(150 - t * 1.5) % (ventana.w + 60) - 30, ventana.y + 16)
        pygame.draw.circle(s, AZUL, centro, 12)
        pygame.draw.circle(s, CELESTE, (centro[0] - 3, centro[1] - 3), 8)
        pygame.draw.circle(s, AGUA, (centro[0] - 5, centro[1] - 6), 3)
        pygame.draw.ellipse(s, PLATA, (centro[0] - 20, centro[1] - 2, 40, 5), 1)
    s.set_clip(None)


def sala(t: float, alerta: float = 0.0, escenario: str = "hangar") -> pygame.Surface:
    """La sala del escenario, con lo que se mueve. alerta (0–1) la tiñe de rojo."""
    s = _fondo_fijo(escenario).copy()
    if escenario == "exterior":
        _espacio(s, pygame.Rect(0, 0, ANCHO_SALA, 56), t, planeta=False)
        centro = (250, 70)
        pygame.draw.circle(s, AZUL, centro, 46)
        pygame.draw.circle(s, VERDE, (centro[0] - 12, centro[1] - 18), 14)
        pygame.draw.circle(s, VERDE, (centro[0] + 16, centro[1] - 30), 8)
        pygame.draw.circle(s, CELESTE, centro, 46, 2)
        for i, x in enumerate((40, 150, 260)):
            s.set_at((x, 41), ROJO if (t * 2 + i) % 1 < 0.5 else PURPURA)
        piso = _fondo_fijo(escenario).subsurface((0, 56, ANCHO_SALA, ALTO_SALA - 56))
        s.blit(piso, (0, 56))
        return s
    if escenario in ("hangar", "comunicaciones", "invernadero", "laboratorio"):
        _espacio(s, pygame.Rect(55, 12, 210, 24), t)
        for x in range(55 + 70, 265, 70):
            pygame.draw.rect(s, GRIS, (x - 1, 12, 2, 24))
    if escenario == "comunicaciones":
        for x in (12, 276):
            for i in range(30):
                y = 27 + int(6 * math.sin(t * 6 + i * 0.5 + x)) * (1 if i % 7 else 0.3)
                s.set_at((x + 2 + i, int(y)), LIMA)
    elif escenario == "laboratorio":
        for i, x in enumerate(range(6, ANCHO_SALA, 70)):
            for k in range(3):
                by = 37 - int((t * 9 + k * 4 + i * 3) % 6)
                s.set_at((x + 4 + k * 7, by), BLANCO)
    elif escenario == "taller" and int(t * 8) % 5 == 0:
        for k in range(6):
            s.set_at((232 + random.randrange(-6, 6), 32 + random.randrange(-4, 2)), AMARILLO)
    elif escenario == "reactor":
        centro = (160, 24)
        pulso = 0.5 + 0.5 * math.sin(t * 3)
        for r, color in ((19, K), (17, PURPURA), (13, ROJO), (9, NARANJA), (5, AMARILLO)):
            pygame.draw.circle(s, color, centro, r + (1 if r < 15 and pulso > 0.5 else 0))
        pygame.draw.circle(s, BLANCO, centro, 2 + int(pulso * 2))
        for k in range(8):
            a = t * 1.5 + k * math.pi / 4
            s.set_at((int(centro[0] + math.cos(a) * 22), int(centro[1] + math.sin(a) * 22)), AMARILLO)
    elif escenario == "oscuridad" and (t * 7) % 9 < 0.4:
        pygame.draw.rect(s, AMARILLO, (150, 6, 20, 2))
    elif escenario == "cuarentena":
        alerta = max(alerta, 0.35)
    elif escenario == "academia" and int(t * 2) % 2:
        pygame.draw.rect(s, (220, 228, 220), (178, 29, 3, 5))
    for i, x in enumerate(range(16, ANCHO_SALA, 64)):
        if escenario in ("oscuridad", "exterior"):
            break
        s.set_at((x, 16), VERDE if (t * 1.5 + i * 0.7) % 2 < 1.4 else VERDEAZUL)
        s.set_at((x + 2, 16), ROJO if (t + i) % 1.3 < 0.4 else PURPURA)
    if alerta > 0:
        capa = pygame.Surface((ANCHO_SALA, ALTO_SALA), pygame.SRCALPHA)
        capa.fill((177, 62, 83, int(70 * alerta * (0.5 + 0.5 * math.sin(t * 5)))))
        s.blit(capa, (0, 0))
        pygame.draw.rect(s, K, (157, 5, 7, 4))
        pygame.draw.rect(s, ROJO if math.sin(t * 8) > 0 else PURPURA, (158, 6, 5, 2))
    return s


def sombra_suelo(s: pygame.Surface, x: int, ancho: int) -> None:
    capa = pygame.Surface((ancho, 3), pygame.SRCALPHA)
    pygame.draw.ellipse(capa, (26, 28, 44, 140), capa.get_rect())
    s.blit(capa, (x - ancho // 2, SUELO - 1))


@cache
def retrato(ruta: str, lado: int = 24) -> pygame.Surface | None:
    """Una imagen pasada a pixel art: se reduce y se amplía sin suavizar."""
    try:
        img = pygame.image.load(ruta).convert_alpha()
    except (pygame.error, FileNotFoundError):
        return None
    pequena = pygame.transform.smoothscale(img, (lado, lado))
    return pygame.transform.scale(pequena, (lado * 3, lado * 3))
