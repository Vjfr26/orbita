"""Los jefes: uno gigante en el último ticket de cada sector.

Las reglas son las de siempre, contadas de otra forma: cada prueba es un trozo de su barra de vida.
Una prueba que pasa es un trozo que el robot le arranca; mientras alguna falle, el jefe ataca. Al
perder un tercio se enfada (fase 2) y ataca dos veces por turno; al perder dos tercios, se desespera
(fase 3) y pega más fuerte. Los trozos de las pruebas ocultas salen como «?» hasta que pasan las visibles.
"""
import math
import random
import re
import zlib
from dataclasses import dataclass

import pygame

from .. import pruebas
from ..progreso import ESCUDO
from . import pixel as px
from .combate import NO_ARRANCA, ROBOT_X, Combate, _cortar, nombre_visible
from .perfiles import Perfil


@dataclass(frozen=True)
class FichaJefe:
    sector: int
    nombre: str
    cuerpo: str
    rampa: str
    extras: tuple[str, ...]
    ataque: str
    ancho: int
    alto: int
    lema: str


JEFES = {
    1: FichaJefe(1, "La Babosa Madre", "cupula", "pantano", ("tentaculos", "ojos3"), "escupir", 58, 34,
                 "Todo bicho del hangar salió de ella"),
    2: FichaJefe(2, "La Reina del Enjambre", "ovalo", "fuego", ("alas", "corona", "antenas"), "enjambre", 46, 44,
                 "Nunca vuela sola"),
    3: FichaJefe(3, "El Acorazado", "caparazon", "acero", ("pinzas", "placas"), "embestir", 66, 36,
                 "Cada coraza que pierde, embiste más fuerte"),
    4: FichaJefe(4, "El Saltamuros", "caparazon", "musgo", ("patas", "cuernos"), "saltar", 56, 42,
                 "Cae desde el techo del almacén"),
    5: FichaJefe(5, "La Antena Loca", "ovalo", "hielo", ("plato", "antenas", "flota"), "laser", 44, 44,
                 "Dispara a todo lo que emite"),
    6: FichaJefe(6, "La Gran Mitosis", "cupula", "musgo", ("nucleo",), "dividir", 60, 40,
                 "Cada golpe la parte en dos"),
    7: FichaJefe(7, "Mutante Cero", "mutante", "ciruela", ("cuernos", "ojos3"), "mutar", 56, 44,
                 "Nunca es el mismo dos veces"),
    8: FichaJefe(8, "El Sin Luz", "sombra", "ciruela", ("tentaculos",), "oscuro", 52, 48,
                 "Sólo se ven sus ojos"),
    9: FichaJefe(9, "El Núcleo Rojo", "nucleo", "fuego", ("aros", "flota"), "rafaga", 48, 48,
                 "El reactor tiene prisa"),
    10: FichaJefe(10, "El Devorador de Órbitas", "gusano", "acero", ("cuernos", "tentaculos", "ojos3", "flota"), "mezcla",
                  72, 48, "Se come estaciones enteras"),
}

ATAQUES_MEZCLA = ("escupir", "enjambre", "embestir", "saltar", "laser", "rafaga")
X_JEFE = 214


def es_jefe(ticket, sector) -> bool:
    """El último ticket de cada sector de la campaña es el del jefe."""
    return sector is not None and bool(sector.tickets) and ticket.id == sector.tickets[-1].id and sector.numero in JEFES


def ficha_de(sector: int) -> FichaJefe:
    return JEFES.get(sector, JEFES[1])


def fase_de(vivas: int, total: int) -> int:
    """1 con más de dos tercios de vida, 2 con más de uno, 3 con menos."""
    if total <= 0:
        return 1
    queda = vivas / total
    return 1 if queda > 2 / 3 else (2 if queda > 1 / 3 else 3)


# ── El dibujo ─────────────────────────────────────────────────────────────

def _contorno(s: pygame.Surface, color: tuple = px.K) -> pygame.Surface:
    """El borde de un píxel, como el de los bichos, también en las piezas sueltas (antenas, corona)."""
    w, h = s.get_size()
    salida = pygame.Surface((w + 2, h + 2), pygame.SRCALPHA)
    silueta = pygame.mask.from_surface(s).to_surface(setcolor=color, unsetcolor=(0, 0, 0, 0))
    for dx, dy in ((0, 1), (2, 1), (1, 0), (1, 2)):
        salida.blit(silueta, (dx, dy))
    salida.blit(s, (1, 1))
    return salida


def _ojo(s: pygame.Surface, x: int, y: int, r: int, fase: int, rojo: bool = False) -> None:
    if rojo:
        pygame.draw.circle(s, px.ROJO, (x, y), r)
        pygame.draw.circle(s, px.AMARILLO, (x, y), max(1, r // 2))
        return
    pygame.draw.circle(s, px.K, (x, y), r + 1)
    pygame.draw.circle(s, px.BLANCO, (x, y), r)
    pupila = max(1, r // 2 + (1 if fase == 3 else 0))
    pygame.draw.circle(s, px.ROJO if fase == 3 else px.K, (x - r // 3, y), pupila)
    if fase >= 2:   # el ceño, que se frunce al enfadarse
        pygame.draw.line(s, px.K, (x - r - 1, y - r - (1 if fase == 3 else 0)), (x + r, y - r + 2), 2)


def _boca(s: pygame.Surface, x: int, y: int, ancho: int, abierta: float) -> None:
    alto = 2 + int(abierta * 5)
    rect = pygame.Rect(x - ancho // 2, y, ancho, alto)
    pygame.draw.ellipse(s, px.K, rect)
    for k in range(rect.x + 1, rect.right - 1, 3):
        pygame.draw.polygon(s, px.BLANCO, [(k, rect.y), (k + 2, rect.y), (k + 1, rect.y + 2)])
        if alto > 3:
            pygame.draw.polygon(s, px.BLANCO, [(k + 1, rect.bottom - 1), (k + 3, rect.bottom - 1), (k + 2, rect.bottom - 3)])


def _cuerpo(s: pygame.Surface, forma: str, w: int, h: int, colores: list, t: float) -> tuple[int, int, int]:
    """Dibuja el cuerpo y devuelve dónde van la cara (x, y) y el ancho de la boca."""
    c0, c1, c2, c3 = colores
    if forma == "cupula":
        base = h - 5
        caja = pygame.Rect(0, 4, w, (base - 4) * 2)
        pygame.draw.ellipse(s, c3, caja)
        pygame.draw.ellipse(s, c2, caja.inflate(-4, -4))
        pygame.draw.ellipse(s, c1, (6, 8, w - 18, base - 12))
        s.fill((0, 0, 0, 0), (0, base, w, h - base))
        pygame.draw.line(s, c3, (2, base - 1), (w - 3, base - 1))
        for k in range(5, w - 5, 7):   # lo que gotea por abajo
            largo = 1 + int((math.sin(t * 2 + k) + 1) * 2)
            pygame.draw.rect(s, c3, (k, base - 1, 3, largo + 1))
            pygame.draw.rect(s, c2, (k + 1, base - 1, 1, largo))
        pygame.draw.circle(s, c0, (w // 3, 11), 3)
        return w // 3, h // 2, w // 3
    if forma == "ovalo":
        pygame.draw.ellipse(s, c3, (w // 6, h // 3, w * 2 // 3, h * 2 // 3))
        pygame.draw.ellipse(s, c2, (w // 6 + 2, h // 3 + 2, w * 2 // 3 - 4, h * 2 // 3 - 4))
        for k in range(3):   # los anillos del abdomen
            y = h // 3 + 8 + k * 6
            pygame.draw.line(s, c3, (w // 6 + 4, y), (w * 5 // 6 - 4, y))
        pygame.draw.ellipse(s, c3, (w // 4, 4, w // 2, h // 2))
        pygame.draw.ellipse(s, c1, (w // 4 + 2, 6, w // 2 - 4, h // 2 - 4))
        pygame.draw.circle(s, c0, (w // 2 - 4, 9), 2)
        return w // 2 - 2, h // 4 + 2, w // 4
    if forma == "caparazon":
        pygame.draw.ellipse(s, c3, (4, 2, w - 8, h - 8))
        pygame.draw.ellipse(s, c2, (6, 4, w - 12, h - 12))
        pygame.draw.ellipse(s, c1, (12, 5, w - 30, h // 3))
        for k in range(1, 4):   # las juntas del caparazón
            x = 4 + (w - 8) * k // 4
            pygame.draw.line(s, c3, (x, 6), (x - 2, h - 12))
        return w // 4, h // 2 - 2, w // 3
    if forma == "sombra":
        pygame.draw.ellipse(s, c3, (4, 0, w - 8, h * 3 // 4))
        flecos = [(4, h * 3 // 8)]
        for k in range(7):
            x = 4 + (w - 8) * (k + 0.5) / 7
            flecos.append((x, h - 2 - int((math.sin(t * 3 + k * 1.7) + 1) * 3)))
            flecos.append((4 + (w - 8) * (k + 1) / 7, h * 5 // 8))
        flecos.append((w - 4, h * 3 // 8))
        pygame.draw.polygon(s, c3, flecos)
        pygame.draw.ellipse(s, (20, 14, 28), (8, 4, w - 16, h // 2))
        return w // 3, h // 4 + 2, 0
    if forma == "nucleo":
        r = min(w, h) // 2 - 4
        centro = (w // 2, h // 2)
        pygame.draw.circle(s, c3, centro, r)
        pygame.draw.circle(s, c2, centro, r - 2)
        latido = 2 + int((math.sin(t * 6) + 1) * 1.5)
        pygame.draw.circle(s, c1, centro, r // 2 + latido)
        pygame.draw.circle(s, c0, centro, r // 3)
        pygame.draw.circle(s, px.BLANCO, (centro[0] - 2, centro[1] - 2), 2)
        return w // 2 - r // 2, h // 2 - r // 2, w // 5
    # gusano: segmentos que se alejan y una cabeza enorme
    for k in range(5, 0, -1):
        x = w * 2 // 3 + k * 4
        y = h // 2 + int(math.sin(t * 2 + k) * 3) - k
        radio = h // 3 - k
        pygame.draw.circle(s, c3, (x, y), radio)
        pygame.draw.circle(s, c2, (x, y), radio - 2)
    pygame.draw.ellipse(s, c3, (2, h // 6, w * 2 // 3, h * 2 // 3))
    pygame.draw.ellipse(s, c2, (4, h // 6 + 2, w * 2 // 3 - 4, h * 2 // 3 - 4))
    pygame.draw.ellipse(s, c1, (10, h // 6 + 3, w // 3, h // 5))
    return w // 4, h // 3 + 2, w // 3


def _extras(s: pygame.Surface, ficha: FichaJefe, forma: str, w: int, h: int, colores: list, t: float, danio: float) -> None:
    c0, c1, c2, c3 = colores
    x_cara = {"ovalo": w // 2, "caparazon": w // 3, "gusano": w // 3}.get(forma, w // 2)
    arriba = {"cupula": 5, "ovalo": 4, "caparazon": 3, "sombra": 1, "nucleo": 4, "gusano": h // 6}.get(forma, 4)
    if "corona" in ficha.extras:
        puntas = [(x_cara - 9, arriba + 2)]
        for k in range(4):
            puntas += [(x_cara - 9 + k * 6 + 3, arriba - 5), (x_cara - 9 + (k + 1) * 6, arriba + 1)]
        puntas.append((x_cara + 15, arriba + 2))
        pygame.draw.polygon(s, px.AMARILLO, [(a, max(0, b)) for a, b in puntas])
        pygame.draw.line(s, px.NARANJA, (x_cara - 9, arriba + 2), (x_cara + 15, arriba + 2))
    if "cuernos" in ficha.extras:
        for lado in (-1, 1):
            base = x_cara + lado * 8
            pygame.draw.polygon(s, px.BLANCO, [(base - 2, arriba + 3), (base + 2, arriba + 3), (base + lado * 6, max(0, arriba - 6))])
            pygame.draw.line(s, px.PLATA, (base, arriba + 3), (base + lado * 5, max(0, arriba - 5)))
    if "antenas" in ficha.extras:
        for lado in (-1, 1):
            punta = (x_cara + lado * 10 + int(math.sin(t * 4 + lado) * 2), 0)
            pygame.draw.line(s, c3, (x_cara + lado * 4, arriba + 2), punta)
            pygame.draw.circle(s, px.AMARILLO if int(t * 3) % 2 else px.NARANJA, punta, 1)
    if "plato" in ficha.extras:
        pygame.draw.ellipse(s, px.PLATA, (x_cara - 8, arriba - 3, 16, 6))
        pygame.draw.line(s, px.GRIS, (x_cara, arriba), (x_cara, arriba - 6))
        pygame.draw.circle(s, px.ROJO if int(t * 5) % 2 else px.AMARILLO, (x_cara, arriba - 6), 1)
    if "placas" in ficha.extras:
        quedan = max(0, 4 - int(danio * 4 + 0.01))
        for k in range(quedan):
            x = 10 + k * (w - 24) // 4
            pygame.draw.rect(s, px.K, (x - 1, arriba + 1, 12, 8))
            pygame.draw.rect(s, px.PLATA, (x, arriba + 2, 10, 6))
            pygame.draw.line(s, px.BLANCO, (x, arriba + 2), (x + 9, arriba + 2))
            s.set_at((x + 2, arriba + 5), px.GRIS)
            s.set_at((x + 7, arriba + 5), px.GRIS)
    if "nucleo" in ficha.extras:
        latido = int((math.sin(t * 4) + 1) * 1.5)
        pygame.draw.circle(s, c0, (w * 2 // 3, h // 2 + 2), 5 + latido)
        pygame.draw.circle(s, px.BLANCO, (w * 2 // 3 - 2, h // 2), 1)
    if "pinzas" in ficha.extras:
        for k, (x, y, r) in enumerate(((2, h - 12, 7), (w - 10, h - 14, 5))):
            abre = int((math.sin(t * 5 + k) + 1) * 1.5)
            pygame.draw.circle(s, c3, (x + r, y), r + 1)
            pygame.draw.circle(s, c1, (x + r, y), r)
            pygame.draw.polygon(s, (0, 0, 0, 0), [(x, y - 1 - abre), (x + r, y), (x, y + 1 + abre)])
    if "patas" in ficha.extras:
        for x in (8, w - 16):
            pygame.draw.rect(s, c3, (x, h - 12, 8, 10))
            pygame.draw.rect(s, c2, (x + 1, h - 11, 6, 8))
            pygame.draw.rect(s, c3, (x - 2, h - 3, 12, 3))
    if "tentaculos" in ficha.extras:
        for k in range(4):
            x0 = 6 + k * (w - 12) // 4
            puntos = [(x0 + int(math.sin(t * 3 + k + i * 0.7) * 2), h - 8 + i * 2) for i in range(5)]
            pygame.draw.lines(s, c3, False, [(a, min(h - 1, b)) for a, b in puntos], 2)
    if "aros" in ficha.extras:
        giro = t * 1.8
        for k in range(2):
            caja = pygame.Rect(0, h // 2 - 5 + k * 6, w, 8)
            inicio = giro + k * math.pi
            pygame.draw.arc(s, px.AMARILLO if k == 0 else px.NARANJA, caja, inicio, inicio + math.pi * 0.9, 1)


def jefe(ficha: FichaJefe, t: float, fase: int = 1, danio: float = 0.0, golpe: bool = False, abierta: float = 0.0,
         forma: int = 0) -> pygame.Surface:
    """El jefe a baja resolución, con su borde. danio (0–1): cuánto le falta; abierta (0–1): la boca."""
    w, h = ficha.ancho, ficha.alto
    s = pygame.Surface((w, h), pygame.SRCALPHA)
    colores = list(px.RAMPAS[ficha.rampa])
    if fase == 3:   # desesperado: se le sube la sangre
        colores = [px.mezclar(c, px.ROJO, 0.12) for c in colores]
    cuerpo = ficha.cuerpo
    if cuerpo == "mutante":
        cuerpo = ("cupula", "ovalo", "caparazon")[forma % 3]
    ox, oy, boca = _cuerpo(s, cuerpo, w, h, colores, t)
    _extras(s, ficha, cuerpo, w, h, colores, t, danio)
    # Las grietas: más cuanto más le has quitado, siempre las mismas
    azar = random.Random(ficha.sector)
    for _ in range(int(danio * 9)):
        x, y = azar.randrange(6, w - 6), azar.randrange(6, max(7, h - 10))
        largo = azar.randrange(3, 7)
        if s.get_at((x, y)).a:
            pygame.draw.line(s, px.K, (x, y), (x + azar.choice((-1, 1)) * largo // 2, y + largo))
    rojo = cuerpo == "sombra"
    if "ojos3" in ficha.extras:
        for dx, dy, r in ((-6, 0, 3), (6, 0, 3), (0, -6, 2)):
            _ojo(s, ox + dx, oy + dy, r, fase, rojo)
    else:
        for dx in (-5, 5):
            _ojo(s, ox + dx, oy, 3, fase, rojo)
    if boca:
        _boca(s, ox, oy + 6, boca, abierta)
    if golpe:
        s.fill((255, 255, 255, 0), special_flags=pygame.BLEND_RGBA_MAX)
    borde = px.K if fase < 3 or golpe else (px.ROJO if int(t * 5) % 2 else px.NARANJA)
    return _contorno(s, borde)


# ── El combate ────────────────────────────────────────────────────────────

class Parte:
    """Una prueba del jefe: un trozo de su barra de vida. Los disparos van al trozo, en el cuerpo del jefe."""

    def __init__(self, nombre: str, oculto: bool, ataque: str) -> None:
        self.nombre, self.oculto = nombre, oculto
        self.mensaje = ""
        self.habilidad = ataque
        self.tam = 8
        self.hp = 1
        self.coraza = False
        self.crias: list = []
        self.estado = "vivo"
        self.golpe = self.muerte = self.visto = 0.0
        self.ataque: dict | None = None
        self.ataques = 0
        self.forma = 0
        self.fila = 0
        self.fase = 0.0
        self.avance = 0.0
        semilla = zlib.crc32(nombre.encode("utf-8"))
        self.dx = (semilla % 1000) / 1000
        self.dy = (semilla // 1000 % 1000) / 1000
        self.x = self.destino = self.base = float(X_JEFE)

    @property
    def vivo(self) -> bool:
        return self.estado == "vivo"

    @property
    def centro(self) -> float:
        return self.x + self.tam / 2


class CombateJefe(Combate):
    """El combate contra el jefe: las mismas reglas, con las pruebas como trozos de un solo monstruo."""

    def __init__(self, perfil: Perfil, arma: tuple[str, str, int, int], sonidos, escudo: int = ESCUDO) -> None:
        self.ficha = ficha_de(perfil.sector)
        super().__init__(perfil, arma, sonidos, escudo)

    def reiniciar(self) -> None:
        super().reiniciar()
        self.fase = 1
        self.dano_turno = self.perfil.dano
        self.nombres: list[str] = []
        self.presente = False
        self.entrada = 0.0
        self.rugio = False
        self.jefe_golpe = 0.0
        self.jefe_ataque: dict | None = None
        self.ataques_jefe = 0
        self.muerte_jefe: float | None = None
        self.cambio_fase: float | None = None
        self.trozos: list[list] = []
        self.forma = 0

    # Dónde está

    @property
    def levita(self) -> bool:
        return "flota" in self.ficha.extras

    @property
    def jefe_x(self) -> float:
        return float(X_JEFE) + (px.ANCHO_SALA - X_JEFE - self.ficha.ancho - 6) / 2

    @property
    def jefe_y(self) -> float:
        y = max(3.0, self.suelo - self.ficha.alto - 1 - (9 if self.levita else 0))
        if self.entrada < 1.0:   # cae del techo
            y -= (1 - self.entrada) ** 2 * (self.ficha.alto + 30)
        elif self.levita:
            y += math.sin(self.t * 1.7) * 2
        return y

    def _y(self, b) -> float:
        if isinstance(b, Parte):
            return self.jefe_y + 6 + b.dy * (self.ficha.alto - 16) - b.tam / 2
        return super()._y(b)

    # Las partes y las fases

    def _nuevo(self, nombre: str, oculto: bool) -> Parte:
        p = Parte(nombre, oculto, self.ficha.ataque)
        self.bichos.append(p)
        return p

    def _colocar(self) -> None:
        for p in self.bichos:
            p.x = p.destino = p.base = self.jefe_x + 4 + p.dx * self.ficha.ancho * 0.5

    @property
    def vivas(self) -> list[Parte]:
        return [b for b in self.bichos if b.vivo]

    @property
    def total(self) -> int:
        return max(1, len(self.nombres))

    def llegar(self, r: pruebas.Resultado) -> None:
        super().llegar(r)
        if r.pruebas and not r.visibles_bien:   # mientras fallen las visibles, las ocultas son trozos «?»
            quedan = {b.nombre for b in self.bichos if b.estado != "muerto"}
            for p in r.pruebas:
                if p.oculta and p.nombre not in quedan:
                    self._nuevo(p.nombre, True)
        nombres = [p.nombre for p in r.pruebas] or ([NO_ARRANCA] if r.problema else [])
        if nombres and (not self.nombres or self.nombres == [NO_ARRANCA]):
            self.nombres = nombres
            self.fase = 1
        for b in self.bichos:   # alguna que no estaba (no debería, pero que no falte en la barra)
            if b.vivo and b.nombre not in self.nombres and (b.nombre != NO_ARRANCA or not self.nombres):
                self.nombres.append(b.nombre)
        if self.vivas and not self.presente:
            self._aparecer()
        # Cuántas veces ataca y cuánto quita, con la fase en la que quedará tras los disparos de este turno
        caen = sum(1 for tipo, _ in self.acciones if tipo == "disparar")
        fase = max(self.fase, fase_de(len(self.vivas) - caen, self.total))
        self.dano_turno = self.perfil.dano + 2 * (fase - 1)
        ataques = [a for a in self.acciones if a[0] == "atacar"]
        if len(self.vivas) <= caen:
            ataques = []
        self.acciones = [a for a in self.acciones if a[0] != "atacar"] + ataques[:1 if fase == 1 else 2]

    def _aparecer(self) -> None:
        """Entra (o vuelve, si algo que ya pasaba ha dejado de pasar) cayendo del techo."""
        self.presente = True
        self.entrada = 0.0
        self.rugio = False
        self.muerte_jefe = None
        self.fase = fase_de(len(self.vivas), self.total)

    def dano_pendiente(self) -> int:
        return sum(self.dano_turno for tipo, _ in self.acciones if tipo == "atacar")

    @property
    def ocupado(self) -> bool:
        cayendo = self.muerte_jefe is not None and self.muerte_jefe < 2.4
        entrando = self.presente and self.entrada < 1.3
        return super().ocupado or self.jefe_ataque is not None or cayendo or entrando

    def _empezar(self) -> None:
        if self.presente and self.entrada < 1.0:   # nadie hace nada hasta que aterriza
            return
        super()._empezar()

    def _morir(self, b) -> None:
        if not isinstance(b, Parte):
            return super()._morir(b)
        b.estado = "muriendo"
        self.caidos_turno += 1
        x, y = b.centro, self._y(b) + b.tam / 2
        self.jefe_golpe = 0.14
        self.sonidos.sonar("metal")
        self._explotar(x, y, list(px.RAMPAS[self.ficha.rampa]) + [px.BLANCO], 22, 70)
        self.destellos.append([x, y, 0.0, 6])
        self.temblor = max(self.temblor, 0.18)
        self.textos.append([random.choice(("¡CRAC!", "¡ZAS!", "¡TOMA!", "¡AU!")), x, y - 10, px.AMARILLO, 0.0, 26])
        if b.nombre in self.nombres:
            self.trozos.append([self.nombres.index(b.nombre), 0.0])
        if not self.vivas:
            self._caer()
            return
        nueva = fase_de(len(self.vivas), self.total)
        if nueva > self.fase:
            self.fase = nueva
            self.cambio_fase = 0.0
            self.sonidos.sonar("fase")
            self.temblor = max(self.temblor, 0.5)
            texto = "¡SE ENFADA!" if nueva == 2 else "¡ÚLTIMA FASE!"
            self.textos.append([texto, px.ANCHO_SALA / 2 + 20, 30, px.ROJO, 0.0, 34])

    def _caer(self) -> None:
        if self.muerte_jefe is None:
            self.muerte_jefe = 0.0
            self.sonidos.sonar("rugido")
            self.acciones = [a for a in self.acciones if a[0] != "atacar"]

    def _atacar(self, b) -> None:
        self.ataques_jefe += 1
        tipo = self.ficha.ataque
        if tipo == "mutar":
            self.forma = self.ataques_jefe % 3
            tipo = ("escupir", "laser", "embestir")[self.forma]
            self.jefe_golpe = 0.1
        elif tipo == "mezcla":
            tipo = ATAQUES_MEZCLA[self.ataques_jefe % len(ATAQUES_MEZCLA)]
        elif tipo == "oscuro":
            tipo = "embestir"
        dano = self.dano_turno
        boca_x = self.jefe_x + 4
        boca_y = self.jefe_y + self.ficha.alto * 0.55
        color = px.RAMPAS[self.ficha.rampa][1]
        if self.fase == 3:
            self.sonidos.sonar("rugido")
        if tipo in ("escupir", "dividir", "rafaga"):
            cuantas = {"escupir": 3, "dividir": 2, "rafaga": 4}[tipo]
            for i in range(cuantas):
                self.disparos.append({"tipo": "baba", "x": boca_x, "y": boca_y + random.uniform(-4, 4), "objetivo": None, "t": 0.0,
                                      "retraso": i * (0.07 if tipo == "rafaga" else 0.16), "dano": dano if i == 0 else 0,
                                      "color": color, "v": 360 if tipo == "rafaga" else 240, "gorda": tipo == "dividir"})
            if tipo == "dividir":
                for lado in (-1, 1):
                    self.sueltas.append([boca_x, boca_y, -60.0 + lado * 15, -70.0, 0.0, self.ficha.nombre + str(lado)])
            self.sonidos.sonar("aparece")
        elif tipo == "enjambre":
            for i in range(5):
                self.disparos.append({"tipo": "cria", "x": boca_x, "y": boca_y + random.uniform(-10, 4), "objetivo": None, "t": 0.0,
                                      "retraso": i * 0.08, "dano": dano if i == 0 else 0, "nombre": self.ficha.nombre + str(i)})
            self.sonidos.sonar("aparece")
        else:
            self.jefe_ataque = {"tipo": tipo, "t": 0.0, "dano": dano, "hecho": False}
            b.ataque = self.jefe_ataque
            self.sonidos.sonar("carga" if tipo == "laser" else "salto")

    DURACION = {"embestir": 0.6, "saltar": 0.85, "laser": 0.9}

    def _animar_ataque(self, b, dt: float) -> None:
        a = b.ataque
        if a is None or a is not self.jefe_ataque:
            return super()._animar_ataque(b, dt)
        a["t"] += dt
        golpea = {"embestir": 0.3, "saltar": 0.45, "laser": 0.55}[a["tipo"]]
        if not a["hecho"] and a["t"] > golpea:
            a["hecho"] = True
            color = px.ROJO if a["tipo"] == "laser" else px.RAMPAS[self.ficha.rampa][1]
            if a["tipo"] == "laser":
                self.sonidos.sonar("rayo")
            self._herir(a["dano"], color)
            self.temblor = max(self.temblor, 0.45 if a["tipo"] == "saltar" else 0.3)
            if a["tipo"] == "saltar":
                for lado in (-1, 1):
                    self._explotar(ROBOT_X + 20 + lado * 14, self.suelo, [px.PLATA, px.GRIS], 12, 40)
        if a["t"] > self.DURACION[a["tipo"]]:
            b.ataque = None
            self.jefe_ataque = None

    # El bucle

    def actualizar(self, dt: float) -> None:
        if self.presente and self.entrada < 1.0:
            self.entrada = min(1.0, self.entrada + dt / 0.9)
        elif self.presente:
            self.entrada += dt
        if self.presente and self.entrada >= 1.0 and not self.rugio:
            self.rugio = True
            self.sonidos.sonar("rugido")
            self.temblor = max(self.temblor, 0.45)
            self._explotar(self.jefe_x + self.ficha.ancho / 2, self.suelo, [px.PLATA, px.GRIS, px.BLANCO], 30, 60)
        super().actualizar(dt)
        self.jefe_golpe = max(0.0, self.jefe_golpe - dt)
        if self.cambio_fase is not None:
            self.cambio_fase += dt
            if self.cambio_fase > 1.2:
                self.cambio_fase = None
        for trozo in list(self.trozos):
            trozo[1] += dt
            if trozo[1] > 0.8:
                self.trozos.remove(trozo)
        if self.muerte_jefe is not None:
            self._reventar(dt)

    def _reventar(self, dt: float) -> None:
        """Revienta a trozos, con explosiones por todo el cuerpo, y al final el gran estallido."""
        antes = self.muerte_jefe
        self.muerte_jefe += dt
        if int(antes * 7) != int(self.muerte_jefe * 7) and self.muerte_jefe < 1.6:
            x = self.jefe_x + random.uniform(4, self.ficha.ancho - 4)
            y = self.jefe_y + random.uniform(4, self.ficha.alto - 4)
            self._explotar(x, y, list(px.RAMPAS[self.ficha.rampa]) + [px.AMARILLO, px.BLANCO], 24, 80)
            self.destellos.append([x, y, 0.0, 8])
            self.sonidos.sonar("explosion")
            self.temblor = max(self.temblor, 0.25)
        if antes < 1.6 <= self.muerte_jefe:
            cx, cy = self.jefe_x + self.ficha.ancho / 2, self.jefe_y + self.ficha.alto / 2
            self._explotar(cx, cy, [px.BLANCO, px.AMARILLO, px.NARANJA, px.ROJO], 120, 160)
            self.destellos.append([cx, cy, 0.0, 22])
            self.fogonazo = 0.08
            self.temblor = 0.8
            self.sonidos.sonar("jefe_cae")
            self.textos.append(["¡JEFE DERROTADO!", px.ANCHO_SALA / 2 + 20, 30, px.AMARILLO, 0.0, 34])
        if self.muerte_jefe > 2.4:
            self.presente = False

    # El dibujo

    def _sprite(self) -> pygame.Surface:
        danio = 1 - len(self.vivas) / self.total if self.nombres else 0.0
        abierta = 1.0 if self.jefe_ataque else (0.5 + 0.5 * math.sin(self.t * 3)) * 0.4
        golpe = self.jefe_golpe > 0 or (self.cambio_fase is not None and int(self.cambio_fase * 12) % 2 == 0)
        forma = 0
        if self.ficha.cuerpo == "mutante":
            forma = int(self.t / 1.6) % 3 if self.fase >= 2 else self.forma
        return jefe(self.ficha, self.t, self.fase, danio, golpe, abierta, forma)

    def _posicion_jefe(self) -> tuple[float, float]:
        x, y = self.jefe_x, self.jefe_y
        a = self.jefe_ataque
        if a:
            avance = min(1.0, a["t"] / self.DURACION[a["tipo"]])
            if a["tipo"] == "embestir":
                x -= math.sin(math.pi * avance) * (x - ROBOT_X - 24)
            elif a["tipo"] == "saltar":
                x -= math.sin(math.pi * avance) * (x - ROBOT_X - 26)
                y -= math.sin(math.pi * avance) * min(34, y + 4)
        elif self.muerte_jefe is None and self.entrada >= 1.0:
            y -= abs(math.sin(self.t * 2.4)) * (2 if self.fase < 3 else 3)
        if self.fase == 3 and self.muerte_jefe is None:
            x += math.sin(self.t * 30) * 0.8
        return x, y

    def dibujar(self, s: pygame.Surface, escena: pygame.Rect, bocadillo: bool, probando: bool, resultado) -> None:
        baja = px.sala(self.t, max(self.alerta, 0.6 if self.vivas else 0.0), self.perfil.escenario)
        exterior = self.perfil.escenario == "exterior"
        x, y = self._posicion_jefe()
        visible = self.presente and (self.muerte_jefe is None or self.muerte_jefe < 1.6)
        if visible:
            sprite = self._sprite()
            if self.muerte_jefe is not None:   # se deshace mientras revienta
                sprite.set_alpha(int(255 * max(0.0, 1 - self.muerte_jefe / 1.6) ** 0.5))
                x += math.sin(self.muerte_jefe * 60) * 2
            if self.entrada >= 0.6:
                px.sombra_suelo(baja, int(x + self.ficha.ancho / 2), self.ficha.ancho - 8)
            baja.blit(sprite, (int(x) - 1, int(y) - 1))
            a = self.jefe_ataque
            if a and a["tipo"] == "laser":
                ojo = (int(x + 6), int(y + self.ficha.alto * 0.4))
                if a["t"] < 0.55:
                    pygame.draw.circle(baja, px.ROJO, ojo, 1 + int(a["t"] * 9))
                    pygame.draw.circle(baja, px.AMARILLO, ojo, 2)
                elif a["t"] < 0.8:
                    pygame.draw.line(baja, px.ROJO, ojo, (ROBOT_X + 14, self.suelo - 8), 6)
                    pygame.draw.line(baja, px.AMARILLO, ojo, (ROBOT_X + 14, self.suelo - 8), 2)
        px.sombra_suelo(baja, int(self.robot_x + 10), 16)
        self._dibujar_robot(baja, exterior)
        self._dibujar_disparos(baja)
        for sx, sy, _, _, edad, nombre in self.sueltas:
            baja.blit(px.monstruo(nombre, int(edad * 8) % 2, False, 10), (int(sx) - 5, int(sy) - 5))
        for dx, dy, edad, tam in self.destellos:
            radio = int(tam * 0.4 + edad * tam * 10)
            pygame.draw.circle(baja, px.BLANCO if edad < 0.1 else px.AMARILLO, (int(dx), int(dy)), radio, 1 if edad > 0.08 else 0)
        for c in self.chispas:
            if 0 <= c[0] < px.ANCHO_SALA and 0 <= c[1] < px.ALTO_SALA:
                baja.set_at((int(c[0]), int(c[1])), c[5])
        if self.ficha.ataque == "oscuro":
            self._oscuridad_jefe(baja, x, y, visible)
        grande = px.ampliar(baja)
        dx = int(math.sin(self.temblor * 70) * 10 * self.temblor)
        dy = int(math.cos(self.temblor * 53) * 6 * self.temblor)
        s.blit(grande, (escena.x + dx, escena.y + dy))
        if self.fogonazo > 0:
            capa = pygame.Surface(escena.size, pygame.SRCALPHA)
            capa.fill((255, 255, 255, int(160 * self.fogonazo / 0.08)))
            s.blit(capa, escena.topleft)
        if self.cambio_fase is not None and self.cambio_fase < 0.6:   # el rojo de cuando se enfada
            capa = pygame.Surface(escena.size, pygame.SRCALPHA)
            capa.fill((*px.ROJO, int(90 * (1 - self.cambio_fase / 0.6))))
            s.blit(capa, escena.topleft)
        for texto, tx, ty, color, edad, tam in self.textos:
            fuente = px.letra(16 if tam < 26 else (24 if tam < 32 else 32), "titulo")
            px.texto_con_sombra(s, texto, fuente, color, (escena.x + int(tx * 4), escena.y + int((ty - edad * 10) * 4)), centro=True)
        pygame.draw.rect(s, px.K, (0, escena.bottom, s.get_width(), 4))
        self._barra(s, escena)
        if bocadillo and not probando and not self.ocupado and self.muerte_jefe is None and self.banner > 2.6:
            primera = next((b for b in self.bichos if b.vivo and not b.oculto and b.mensaje), None)
            if primera:
                self._bocadillo_jefe(s, escena, primera, resultado)
        if probando:
            texto = "Cargando el cañón…" + "." * (int(self.t * 3) % 3)
            px.texto_con_sombra(s, texto, px.letra(22), px.AGUA, (escena.x + ROBOT_X * 4, escena.y + 40))
        elif not self.presente and self.nombres and resultado and not self.ocupado:
            px.texto_con_sombra(s, "EL JEFE YA CAYÓ", px.letra(24, "titulo"), px.VERDE, (escena.centerx + 80, escena.y + 150),
                                desplazamiento=3, centro=True)
        self._dibujar_combo(s, escena)

    def _oscuridad_jefe(self, baja: pygame.Surface, x: float, y: float, visible: bool) -> None:
        """Como la caza a oscuras: la linterna, lo que brilla, y de él sólo los ojos."""
        sombra = pygame.Surface(baja.get_size(), pygame.SRCALPHA)
        sombra.fill((6, 6, 14, 230))
        origen = (int(self.robot_x) + 18, self.suelo - 7)
        for alfa, abre in ((150, 30), (90, 22), (40, 14)):
            pygame.draw.polygon(sombra, (6, 6, 14, alfa), [origen, (origen[0] + 150, origen[1] - abre), (origen[0] + 150, origen[1] + abre)])
        pygame.draw.circle(sombra, (6, 6, 14, 120), (int(self.robot_x) + 10, self.suelo - 10), 16)
        luces = [(d["x"], d["y"], 18) for d in self.disparos if d["retraso"] <= 0] + [(a, b, 26) for a, b, _, _ in self.destellos]
        if visible and (self.jefe_ataque or self.jefe_golpe > 0 or self.cambio_fase is not None):
            luces.append((x + self.ficha.ancho / 2, y + self.ficha.alto / 2, self.ficha.ancho * 0.7))
        for lx, ly, r in luces:
            for alfa, factor in ((120, 1.0), (40, 0.6)):
                pygame.draw.circle(sombra, (6, 6, 14, alfa), (int(lx), int(ly)), int(r * factor))
        baja.blit(sombra, (0, 0))
        if visible and self.muerte_jefe is None:
            silueta = pygame.mask.from_surface(self._sprite()).to_surface(setcolor=(70, 52, 96, 70), unsetcolor=(0, 0, 0, 0))
            baja.blit(silueta, (int(x) - 1, int(y) - 1))
            ojo_y = int(y + self.ficha.alto // 4 + 2)
            for ox in (-5, 5):
                pygame.draw.circle(baja, px.ROJO, (int(x + self.ficha.ancho // 3 + ox), ojo_y), 2)
                baja.set_at((int(x + self.ficha.ancho // 3 + ox), ojo_y), px.AMARILLO)

    def _barra(self, s: pygame.Surface, escena: pygame.Rect) -> None:
        """La vida del jefe por trozos: uno por prueba, con las marcas de donde cambia de fase."""
        if not self.nombres or not self.presente or (self.muerte_jefe is not None and self.muerte_jefe > 1.6):
            return
        caja = pygame.Rect(250, escena.y + 36, 520, 22)
        color_nombre = px.ROJO if self.fase == 3 else (px.NARANJA if self.fase == 2 else px.AMARILLO)
        px.texto_con_sombra(s, self.ficha.nombre.upper(), px.letra(16, "titulo"), color_nombre, (caja.x, caja.y - 24))
        fase = px.letra(22).render(f"FASE {self.fase}/3", False, px.BLANCO)
        s.blit(fase, (caja.right - fase.get_width(), caja.y - 26))
        pygame.draw.rect(s, px.K, caja.inflate(8, 8))
        pygame.draw.rect(s, px.GRAFITO, caja.inflate(4, 4))
        estado = {b.nombre: b for b in self.bichos if b.estado != "muerto"}
        n = len(self.nombres)
        hueco = 3 if n < 40 else 1
        ancho = (caja.w - hueco * (n - 1)) / n
        rotos = dict(self.trozos)
        for i, nombre in enumerate(self.nombres):
            r = pygame.Rect(int(caja.x + i * (ancho + hueco)), caja.y, max(1, int(ancho)), caja.h)
            b = estado.get(nombre)
            if b is not None and b.vivo and b.oculto:
                pygame.draw.rect(s, px.MARINO, r)
                if r.w >= 10:
                    interrogante = px.letra(20).render("?", False, px.PLATA)
                    s.blit(interrogante, interrogante.get_rect(center=r.center))
            elif b is not None and b.vivo:
                color = (px.NARANJA, px.ROJO, px.mezclar(px.ROJO, px.PURPURA, 0.4))[self.fase - 1]
                if b.golpe > 0:
                    color = px.BLANCO
                pygame.draw.rect(s, color, r)
                pygame.draw.line(s, px.mezclar(color, px.BLANCO, 0.5), r.topleft, (r.right - 1, r.y), 3)
            else:
                pygame.draw.rect(s, (24, 26, 40), r)
                if i in rotos:   # el trozo que acaba de saltar se rompe y cae
                    edad = rotos[i]
                    for k in range(4):
                        tx = r.x + (k % 2) * r.w // 2 + int((k % 2 - 0.5) * edad * 40)
                        ty = r.y + (k // 2) * r.h // 2 + int(edad * edad * 160)
                        pygame.draw.rect(s, px.mezclar(px.AMARILLO, px.ROJO, min(1.0, edad)), (tx, ty, max(2, r.w // 2), r.h // 2))
        for corte in (n * 2 / 3, n / 3):   # donde se enfada
            if 0 < corte < n:
                x = int(caja.x + corte * (ancho + hueco) - hueco / 2)
                pygame.draw.rect(s, px.K, (x - 2, caja.y - 7, 4, caja.h + 14))
                pygame.draw.rect(s, px.AMARILLO, (x - 1, caja.y - 5, 2, caja.h + 10))
        vivas = [b for b in self.bichos if b.vivo and not b.oculto]
        if vivas:
            fuente = px.letra(20)
            texto = _cortar("Lo sostienen: " + " · ".join(nombre_visible(b.nombre) for b in vivas), fuente, caja.w)
            s.blit(fuente.render(texto, False, px.PLATA), (caja.x, caja.bottom + 8))

    def _dibujar_combo(self, s: pygame.Surface, escena: pygame.Rect) -> None:
        super()._dibujar_combo(s, escena.move(0, 96))   # debajo de la barra, entre el robot y el jefe

    def _bocadillo_jefe(self, s: pygame.Surface, escena: pygame.Rect, b, resultado) -> None:
        """Lo que dice la prueba de delante, a la izquierda del jefe y apuntándole."""
        lineas = [l for l in b.mensaje.splitlines() if l.strip()][:3]
        if resultado and resultado.problema:
            m = re.search(r"línea (\d+)", resultado.problema)
            lineas = ["¡Tu código no arranca!", f"Mira la línea {m[1]}." if m else "Mira la consola."]
        if not lineas:
            return
        fuente = px.letra(20)
        lineas = [_cortar(l, fuente, 330) for l in lineas]
        caja = pygame.Rect(0, 0, max(fuente.size(l)[0] for l in lineas) + 24, len(lineas) * 20 + 14)
        punta_y = escena.y + int(self.jefe_y + self.ficha.alto * 0.4) * 4
        caja.midright = (escena.x + int(self.jefe_x) * 4 - 22, punta_y)
        caja.clamp_ip(pygame.Rect(240, escena.y + 96, s.get_width() - 248, escena.h - 104))
        pygame.draw.rect(s, px.K, caja.inflate(6, 6))
        pygame.draw.rect(s, px.BLANCO, caja)
        punta = [(caja.right, caja.centery - 8), (caja.right, caja.centery + 8), (caja.right + 14, caja.centery)]
        pygame.draw.polygon(s, px.K, [(a + 3, c) for a, c in punta])
        pygame.draw.polygon(s, px.BLANCO, punta)
        px.texto_con_sombra(s, nombre_visible(b.nombre).upper(), px.letra(12, "titulo"), px.AMARILLO, (caja.x, caja.y - 18))
        for i, linea in enumerate(lineas):
            color = px.VERDEAZUL if linea.startswith("esperaba") else (px.ROJO if linea.startswith("sale") else px.K)
            s.blit(fuente.render(linea, False, color), (caja.x + 12, caja.y + 7 + i * 20))
