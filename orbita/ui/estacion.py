"""La estación: un corte de la nave con sus once salas, por el que el robot se pasea de una a otra.

La primera es la Academia, para quien empieza de cero; luego vienen los diez sectores. Cada sector
se abre al reparar todos los tickets del anterior, y su jefe espera en el último ticket. A la
derecha, los tickets (o las lecciones) de la sala en la que está o a la que va el robot.
"""
import math
from datetime import date
from functools import cache

import pygame

from ..contenido import ACADEMIA
from ..progreso import rango
from . import pixel as px
from .jefes import JEFES, jefe
from .tema import (
    ALTO, AMBAR, ANCHO, CIAN, COLOR_TIPO, ELEVADA, LINEA, NOMBRE_TIPO, SUPERFICIE, TENUE, TEXTO,
    brillo, estrella, fuente, llama,
)

PLAN = ["Arranque", "Bucles y listas", "Funciones y errores", "Diccionarios y JSON", "Archivos y texto",
        "Clases", "Pruebas", "Depuración", "Rendimiento", "Proyecto final"]
# Las salas del mapa: la 0 es la Academia y la 1 + i es el sector i
NOMBRES = ["Academia"] + PLAN
ESCENARIOS = ["academia"] + px.ESCENARIOS
SALAS = len(NOMBRES)

# El mapa, a baja resolución: se amplía ×4 como las salas de combate
MAPA_ANCHO, MAPA_ALTO = 172, 168
MAPA = pygame.Rect(16, 76, MAPA_ANCHO * px.ESCALA, MAPA_ALTO * px.ESCALA)
PANEL = pygame.Rect(722, 76, ANCHO - 722 - 18, 676)
COLUMNAS, FILAS, ANCHO_SALA, ALTO_SALA = (2, 46, 90, 134), (6, 60, 114), 36, 40
# En zigzag: cuatro salas por piso, se baja por la escalera del extremo y al final se sale fuera
CASILLAS = [(0, 0), (1, 0), (2, 0), (3, 0), (3, 1), (2, 1), (1, 1), (0, 1), (0, 2), (1, 2), (2, 2)]
EXTERIOR = pygame.Rect(90, 114, 80, 40)
VELOCIDAD = 70   # píxeles del mapa por segundo


def sala_rect(i: int) -> pygame.Rect:
    if i == SALAS - 1:
        return EXTERIOR.copy()
    col, fila = CASILLAS[i]
    return pygame.Rect(COLUMNAS[col], FILAS[fila], ANCHO_SALA, ALTO_SALA)


def punto(i: int) -> tuple[float, float]:
    """Dónde pisa el robot en cada sala: a un tercio, en la línea de las escaleras, y sobre el suelo."""
    return COLUMNAS[CASILLAS[i][0]] + 12, sala_rect(i).bottom - 5


def camino(desde: int, hasta: int) -> list[tuple[float, float]]:
    """De sala en sala por el zigzag: siempre en horizontal por los pasillos o en vertical por las escaleras."""
    paso = 1 if hasta >= desde else -1
    return [punto(i) for i in range(desde + paso, hasta + paso, paso)]


def vecina(i: int, tecla: int) -> int | None:
    dc, df = {pygame.K_LEFT: (-1, 0), pygame.K_RIGHT: (1, 0), pygame.K_UP: (0, -1), pygame.K_DOWN: (0, 1)}.get(tecla, (0, 0))
    if (dc, df) == (0, 0):
        return None
    if i == SALAS - 1:   # desde fuera sólo se vuelve a entrar
        return SALAS - 2 if dc == -1 else None
    col, fila = CASILLAS[i]
    destino = (col + dc, fila + df)
    if destino in ((2, 2), (3, 2)):
        return SALAS - 1
    return CASILLAS.index(destino) if destino in CASILLAS[:-1] else None


@cache
def _estrellas_fondo() -> list[tuple[int, int, float]]:
    import random

    azar = random.Random(7)
    return [(azar.randrange(MAPA_ANCHO), azar.randrange(MAPA_ALTO), azar.random()) for _ in range(140)]


@cache
def _jefe_pequeno(sector: int, fotograma: int) -> pygame.Surface:
    """El jefe en su sala, en pequeño: grande para la sala, pero sin taparla."""
    img = jefe(JEFES[sector], fotograma * 0.5, 1, 0.0, False, 0.3 * fotograma)
    escala = min(15 / img.get_height(), 16 / img.get_width())
    return pygame.transform.scale(img, (max(6, round(img.get_width() * escala)), max(6, round(img.get_height() * escala))))


def robot_mini(estado: str, t: float) -> pygame.Surface:
    """El robot del mapa: 9×11, el mismo de las salas en pequeño."""
    s = pygame.Surface((9, 11), pygame.SRCALPHA)
    K, P, G, A = px.K, px.PLATA, px.GRIS, px.AGUA
    s.set_at((3, 0), px.AMARILLO if int(t * 2) % 2 == 0 else px.NARANJA)
    s.set_at((3, 1), K)
    pygame.draw.rect(s, K, (0, 2, 8, 5))
    pygame.draw.rect(s, P, (1, 3, 6, 3))
    if estado == "subir":
        pygame.draw.rect(s, G, (2, 3, 4, 2))   # de espaldas
    else:
        pygame.draw.rect(s, px.MARINO, (4, 3, 3, 2))
        s.set_at((5, 3), A)
    pygame.draw.rect(s, K, (1, 6, 6, 3))
    pygame.draw.rect(s, G, (2, 7, 4, 1))
    paso = int(t * 10) % 2 if estado in ("andar", "subir") else 0
    for i, x in enumerate((2, 5)):
        alto = 2 - (paso if i == 0 else 1 - paso)
        pygame.draw.rect(s, K, (x - 1, 9, 2, alto))
    if estado == "subir":   # los brazos, a la escalera
        s.set_at((0, 6 + paso), P)
        s.set_at((7, 7 - paso), P)
    return s


class Estacion:
    def __init__(self, app) -> None:
        self.app = app
        self.t = 0.0
        # Quien no ha reparado nada de la campaña empieza en la Academia; quien ya sabe, se va a la derecha
        hay_campana = any(app.progreso.estrellas(t) for s in app.sectores for t in s.tickets)
        self.sala = 1 if hay_campana else 0
        self.encima_ticket = -1
        self.encima_sala = -1
        self.filas: list[pygame.Rect] = []
        self.boton_practica = px.BotonPixel("Práctica", pygame.Rect(204, 14, 120, 36), app.ir_a_practica, px.VERDEAZUL, 20)
        self.robot: list[float] | None = None
        self.en = self.sala   # la sala en la que está o por la que pasa el robot
        self.ruta: list[tuple[float, float]] = []
        self.mira = 1
        self.cerrada: tuple[int, float] | None = None

    @property
    def sector(self) -> int:
        """El sector de la sala elegida (0 es el sector 1), o ACADEMIA."""
        return ACADEMIA if self.sala == 0 else self.sala - 1

    @sector.setter
    def sector(self, valor: int) -> None:
        self.sala = 0 if valor == ACADEMIA else valor + 1
        if self.robot is None:
            self.en = self.sala

    def salir(self) -> None:
        pass

    def _sector_de(self, i: int):
        if i == 0:
            return self.app.academia
        return self.app.sectores[i - 1] if i - 1 < len(self.app.sectores) else None

    def _abierta(self, i: int) -> bool:
        """La Academia y el sector 1 siempre; cada sector siguiente, al terminar el anterior."""
        if i <= 1:
            return i == 0 or bool(self.app.sectores)
        anterior, sector = self._sector_de(i - 1), self._sector_de(i)
        return sector is not None and all(self.app.progreso.estrellas(t) > 0 for t in anterior.tickets)

    def _jefe_vencido(self, i: int) -> bool:
        sector = self._sector_de(i)
        return i > 0 and sector is not None and self.app.progreso.estrellas(sector.tickets[-1]) >= 2

    # Moverse

    def ir_a(self, i: int) -> None:
        if not 0 <= i < SALAS:
            return
        if not self._abierta(i):
            self.cerrada = (i, self.t)
            self.app.sonidos.sonar("fallo")
            return
        if i == self.sala and self.ruta:
            return
        self.app.sonidos.sonar("clic")
        self.sala = i
        if self.robot is None:
            self.en = i
            return
        if self.ruta:   # a medio camino: sigue hasta la siguiente sala si va hacia allí, o vuelve a la anterior
            siguiente = next(k for k in range(SALAS) if punto(k) == self.ruta[0])
            if (i - self.en) * (siguiente - self.en) > 0:
                self.ruta = [punto(siguiente)] + camino(siguiente, i)
            else:
                self.ruta = [punto(self.en)] + camino(self.en, i)
        else:
            self.ruta = camino(self.en, i)

    def _sala_en(self, pos: tuple[int, int]) -> int:
        x = (pos[0] - MAPA.x) / px.ESCALA
        y = (pos[1] - MAPA.y) / px.ESCALA
        return next((i for i in range(SALAS) if sala_rect(i).inflate(4, 4).collidepoint(x, y)), -1)

    def evento(self, e: pygame.event.Event) -> None:
        if self.boton_practica.evento(e, self.app.sonidos):
            return
        if e.type == pygame.KEYDOWN and e.key == pygame.K_p:
            self.app.ir_a_practica()
            return
        if e.type == pygame.MOUSEMOTION:
            self.encima_ticket = next((i for i, r in enumerate(self.filas) if r.collidepoint(e.pos)), -1)
            self.encima_sala = self._sala_en(e.pos) if MAPA.collidepoint(e.pos) else -1
        sector = self._sector_de(self.sala)
        if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
            if MAPA.collidepoint(e.pos):
                i = self._sala_en(e.pos)
                if i >= 0:
                    self.ir_a(i)
                return
            for i, r in enumerate(self.filas):
                if sector and r.collidepoint(e.pos) and self.app.progreso.abierto(sector, i):
                    self.app.sonidos.sonar("clic")
                    self.app.abrir_ticket(sector.tickets[i])
                    return
        if e.type == pygame.KEYDOWN:
            if e.key in (pygame.K_LEFT, pygame.K_RIGHT, pygame.K_UP, pygame.K_DOWN):
                destino = vecina(self.sala, e.key)
                if destino is not None:
                    self.ir_a(destino)
            elif e.key in (pygame.K_RETURN, pygame.K_KP_ENTER) and sector:
                progreso = self.app.progreso
                pendiente = next((t for i, t in enumerate(sector.tickets) if progreso.abierto(sector, i) and not progreso.estrellas(t)), None)
                if pendiente:
                    self.app.abrir_ticket(pendiente)

    def actualizar(self, dt: float) -> None:
        self.t += dt
        if self.robot is None:   # aparece donde se quedó
            self.robot = list(punto(self.sala))
            self.en = self.sala
        avance = VELOCIDAD * dt
        while self.ruta and avance > 0:
            x, y = self.ruta[0]
            dx, dy = x - self.robot[0], y - self.robot[1]
            distancia = math.hypot(dx, dy)
            if distancia <= avance:
                self.robot = [x, y]
                avance -= distancia
                self.ruta.pop(0)
                self.en = next(i for i in range(SALAS) if punto(i) == (x, y))
                if not self.ruta:
                    self.app.sonidos.sonar("blip")
            else:
                self.robot[0] += dx / distancia * avance
                self.robot[1] += dy / distancia * avance
                if abs(dx) > 0.01:
                    self.mira = 1 if dx > 0 else -1
                avance = 0

    @property
    def estado_robot(self) -> str:
        if not self.ruta:
            return "quieto"
        x, y = self.ruta[0]
        return "subir" if abs(x - self.robot[0]) < 0.01 and abs(y - self.robot[1]) > 0.01 else "andar"

    # Dibujo

    def dibujar(self, s: pygame.Surface, dt: float) -> None:
        if self.robot is None:
            self.actualizar(0.0)
        s.fill((10, 12, 24))
        self._hud(s)
        self._mapa(s)
        self._panel(s)
        pista = "Flechas o clic: mover el robot  ·  Intro: el siguiente pendiente  ·  P: práctica  ·  M: música"
        px.texto_con_sombra(s, pista, px.letra(20), px.PLATA, (MAPA.x, ALTO - 34))

    def _hud(self, s: pygame.Surface) -> None:
        p = self.app.progreso
        pygame.draw.rect(s, (18, 20, 36), (0, 0, ANCHO, 64))
        pygame.draw.rect(s, px.K, (0, 62, ANCHO, 2))
        px.texto_con_sombra(s, "ÓRBITA", px.letra(24, "titulo"), px.BLANCO, (24, 18), desplazamiento=3)
        brillo(s, (176, 32), 12, CIAN, 0.7 + 0.2 * math.sin(self.t * 3))
        pygame.draw.rect(s, px.K, (172, 28, 9, 9))
        pygame.draw.rect(s, px.AGUA, (174, 30, 5, 5))
        self.boton_practica.dibujar(s)
        if not p.ejercicios.get(f"DIA-{date.today():%Y%m%d}", {}).get("estrellas"):
            r = self.boton_practica.rect
            pygame.draw.rect(s, px.K, (r.right - 10, r.y - 6, 12, 12))
            pygame.draw.rect(s, px.AMARILLO if int(self.t * 3) % 2 else px.NARANJA, (r.right - 8, r.y - 4, 8, 8))
        nombre, minimo, siguiente = rango(p.xp)
        x = 360
        px.texto_con_sombra(s, "RANGO", px.letra(12, "titulo"), px.PLATA, (x, 10))
        px.texto_con_sombra(s, nombre, px.letra(28), px.AMARILLO, (x, 26))
        inicio = x + max(170, px.letra(28).size(nombre)[0] + 24)
        avance = 1.0 if siguiente is None else (self.app.xp_mostrada - minimo) / max(1, siguiente - minimo)
        celdas = 20
        for k in range(celdas):
            celda = pygame.Rect(inicio + k * 15, 32, 12, 14)
            lleno = k < round(max(0.0, min(1.0, avance)) * celdas)
            pygame.draw.rect(s, px.K, celda.inflate(4, 4))
            pygame.draw.rect(s, px.AGUA if lleno else px.GRAFITO, celda)
            if lleno:
                pygame.draw.line(s, px.BLANCO, celda.topleft, (celda.right - 1, celda.y), 2)
        texto_xp = f"{int(self.app.xp_mostrada)} XP" + (f" / {siguiente}" if siguiente else "")
        s.blit(px.letra(20).render(texto_xp, False, px.PLATA), (inicio, 8))
        racha = p.racha_vigente()
        fx = ANCHO - 270
        llama(s, fx, 48, 26, bool(racha), self.t)
        px.texto_con_sombra(s, str(racha), px.letra(20, "titulo"), px.AMARILLO if racha else px.GRIS, (fx + 18, 20))
        s.blit(px.letra(20).render("días seguidos", False, px.PLATA), (fx + 18 + px.letra(20, "titulo").size(str(racha))[0] + 10, 22))
        todos = [tk for sec in [self.app.academia, *self.app.sectores] for tk in sec.tickets]
        _estrella(s, (ANCHO - 76, 32), 12, px.AMARILLO)
        px.texto_con_sombra(s, str(sum(p.estrellas(tk) for tk in todos)), px.letra(20, "titulo"), px.BLANCO, (ANCHO - 58, 20))

    # El mapa

    def _mapa(self, s: pygame.Surface) -> None:
        baja = pygame.Surface((MAPA_ANCHO, MAPA_ALTO))
        baja.fill((10, 12, 28))
        for x, y, p in _estrellas_fondo():
            color = px.BLANCO if (self.t * 1.5 + p * 9) % 4 < 3.4 else px.GRIS
            baja.set_at(((x - int(self.t * (1 + 3 * p))) % MAPA_ANCHO, y), color if p > 0.45 else px.GRAFITO)
        self._casco(baja)
        for i in range(SALAS - 1):
            self._union(baja, i)
        for i in range(SALAS):
            self._sala(baja, i)
        self._dibujar_robot(baja)
        grande = px.ampliar(baja)
        s.blit(grande, MAPA.topleft)
        pygame.draw.rect(s, px.K, MAPA.inflate(6, 6), 3)
        for i in range(SALAS):
            self._rotulo(s, i)

    def _casco(self, baja: pygame.Surface) -> None:
        """La nave en L: dos pisos enteros y medio tercero; lo que falta abajo a la derecha es el espacio."""
        trozos = (pygame.Rect(0, 2, MAPA_ANCHO, 103), pygame.Rect(0, 104, 86, 54))
        for trozo in trozos:
            pygame.draw.rect(baja, px.K, trozo.inflate(2, 2))
        for trozo in trozos:
            pygame.draw.rect(baja, (40, 46, 70), trozo)
            for x in range(trozo.x + 8, trozo.right, 16):
                pygame.draw.line(baja, (34, 40, 62), (x, trozo.y + 1), (x, trozo.bottom - 1))
            for y in range(trozo.y + 4, trozo.bottom, 10):
                baja.set_at((trozo.x + 1, y), px.GRIS)
        pygame.draw.line(baja, px.GRIS, (0, 2), (MAPA_ANCHO - 1, 2))
        pygame.draw.line(baja, px.GRIS, (86, 0), (86, 2))   # la antena
        baja.set_at((86, 0), px.ROJO if int(self.t * 2) % 2 else px.PURPURA)

    def _union(self, baja: pygame.Surface, i: int) -> None:
        """El pasillo o la escalera entre una sala y la siguiente."""
        a, b = sala_rect(i), sala_rect(i + 1)
        (x0, y0), (x1, y1) = punto(i), punto(i + 1)
        abierta = self._abierta(i + 1)
        if y0 == y1:   # pasillo
            izquierda, derecha = (a, b) if a.x < b.x else (b, a)
            pasillo = pygame.Rect(izquierda.right, int(y0) - 10, derecha.x - izquierda.right, 15)
            pygame.draw.rect(baja, px.K, pasillo.inflate(0, 2))
            pygame.draw.rect(baja, (30, 34, 54), pasillo)
            pygame.draw.rect(baja, px.GRIS, (pasillo.x, int(y0), pasillo.w, 5))
            pygame.draw.line(baja, px.PLATA, (pasillo.x, int(y0)), (pasillo.right - 1, int(y0)))
            luz = px.VERDE if abierta else px.ROJO
            baja.set_at((pasillo.centerx, pasillo.y + 2), luz if int(self.t * 2) % 3 else px.mezclar(luz, px.K, 0.5))
        else:          # escalera: del suelo de arriba al de abajo
            x = int(x0)
            arriba = int(min(y0, y1))
            abajo = int(max(y0, y1))
            pozo = pygame.Rect(x - 5, arriba, 11, abajo - arriba)
            pygame.draw.rect(baja, px.K, pozo.inflate(2, 0))
            pygame.draw.rect(baja, (26, 30, 48), pozo)
            for lado in (x - 3, x + 3):
                pygame.draw.line(baja, px.GRIS, (lado, arriba), (lado, abajo))
            for y in range(arriba + 2, abajo, 3):
                pygame.draw.line(baja, px.PLATA, (x - 3, y), (x + 3, y))

    def _sala(self, baja: pygame.Surface, i: int) -> None:
        r = sala_rect(i)
        escenario = ESCENARIOS[i]
        abierta = self._abierta(i)
        if escenario == "exterior":
            self._exterior(baja, r)
        else:
            self._interior(baja, r, escenario)
        sector = self._sector_de(i)
        if sector and abierta and i == 0:
            # La Academia: una luz por lección, encendida al aprobarla
            n = len(sector.tickets)
            x0 = r.right - 3 - n
            for k, ticket in enumerate(sector.tickets):
                baja.set_at((x0 + k, r.y + 4), px.VERDE if self.app.progreso.estrellas(ticket) else px.GRAFITO)
        elif sector and abierta:
            # Las luces de los tickets: verde si está reparado, la del jefe en rojo mientras siga vivo
            n = len(sector.tickets)
            x0 = r.right - 3 - n * 2
            for k, ticket in enumerate(sector.tickets):
                hecho = self.app.progreso.estrellas(ticket) > 0
                jefe_vivo = k == n - 1 and not self._jefe_vencido(i)
                color = px.VERDE if hecho and not jefe_vivo else (px.ROJO if jefe_vivo and int(self.t * 3 + i) % 2 else px.GRAFITO)
                if k == n - 1 and hecho and jefe_vivo:
                    color = px.AMARILLO
                baja.set_at((x0 + k * 2, r.y + 4), color)
            if i in JEFES and self._jefe_vencido(i):   # la bandera de que el sector es tuyo
                bx, suelo = r.right - 9, r.bottom - 5
                ondea = int(self.t * 4 + i) % 2
                pygame.draw.line(baja, px.K, (bx + 1, suelo), (bx + 1, suelo - 14))
                pygame.draw.line(baja, px.PLATA, (bx, suelo), (bx, suelo - 14))
                pygame.draw.rect(baja, px.K, (bx + 1, suelo - 15, 8, 6))
                pygame.draw.rect(baja, px.VERDE, (bx + 1, suelo - 14, 7 - ondea, 4))
                baja.set_at((bx + 4, suelo - 12), px.AMARILLO)
            elif i in JEFES:
                img = _jefe_pequeno(i, int(self.t * 3 + i) % 2)
                jx = r.right - img.get_width() - 2
                jy = r.bottom - 5 - img.get_height() - int(abs(math.sin(self.t * 2 + i)))
                if escenario == "oscuridad":   # a oscuras sólo se le ven los ojos
                    baja.set_at((jx + 3, jy + 4), px.ROJO)
                    baja.set_at((jx + 6, jy + 4), px.ROJO)
                else:
                    baja.blit(img, (jx, jy))
        if not abierta:
            capa = pygame.Surface(r.size, pygame.SRCALPHA)
            capa.fill((8, 8, 18, 190))
            baja.blit(capa, r.topleft)
            temblor = 0
            if self.cerrada and self.cerrada[0] == i and self.t - self.cerrada[1] < 0.4:
                temblor = int(math.sin((self.t - self.cerrada[1]) * 60) * 2)
            _candado(baja, r.centerx - 3 + temblor, r.centery - 5)
        if i == self.sala:   # la sala elegida, con un marco que parpadea
            color = px.AMARILLO if int(self.t * 3) % 2 else px.NARANJA
            pygame.draw.rect(baja, color, r.inflate(2, 2), 1)
        elif i == self.encima_sala and abierta:
            pygame.draw.rect(baja, px.PLATA, r.inflate(2, 2), 1)

    def _interior(self, baja: pygame.Surface, r: pygame.Rect, escenario: str) -> None:
        pared, junta = px.PARED[escenario]
        t = self.t
        pygame.draw.rect(baja, px.K, r.inflate(2, 2))
        pygame.draw.rect(baja, pared, r)
        for x in range(r.x + 12, r.right, 12):
            pygame.draw.line(baja, junta, (x, r.y + 2), (x, r.bottom - 6))
        pygame.draw.rect(baja, px.GRIS, (r.x, r.y, r.w, 2))
        pygame.draw.line(baja, px.PLATA, r.topleft, (r.right - 1, r.y))
        suelo = {"invernadero": (70, 90, 80), "reactor": (80, 50, 60), "oscuridad": px.GRAFITO, "academia": (96, 78, 70)}.get(escenario, px.GRIS)
        pygame.draw.rect(baja, suelo, (r.x, r.bottom - 5, r.w, 5))
        pygame.draw.line(baja, px.mezclar(suelo, px.BLANCO, 0.35), (r.x, r.bottom - 5), (r.right - 1, r.bottom - 5))
        x, y = r.x, r.y
        if escenario in ("hangar", "comunicaciones", "invernadero", "laboratorio"):
            ventana = pygame.Rect(x + 4, y + 9, 18, 9)
            pygame.draw.rect(baja, px.GRIS, ventana.inflate(2, 2))
            pygame.draw.rect(baja, (10, 12, 28), ventana)
            for k in range(4):
                baja.set_at((ventana.x + (k * 5 + int(t * 2)) % ventana.w, ventana.y + 2 + (k * 3) % 6), px.BLANCO if k % 2 else px.PLATA)
        if escenario == "academia":
            pizarra = pygame.Rect(x + 9, y + 9, 22, 13)
            pygame.draw.rect(baja, (120, 80, 60), pizarra.inflate(2, 2))
            pygame.draw.rect(baja, (30, 64, 52), pizarra)
            for fila, largo in enumerate((12, 8, 14)):
                pygame.draw.line(baja, (220, 228, 220) if fila != 1 else px.AGUA, (pizarra.x + 2 + (3 if fila == 1 else 0), pizarra.y + 3 + fila * 3),
                                 (pizarra.x + 2 + largo, pizarra.y + 3 + fila * 3))
            if int(t * 2) % 2:
                baja.set_at((pizarra.x + 17, pizarra.y + 9), (220, 228, 220))
            for dx in (20, 28):   # los pupitres
                pygame.draw.rect(baja, (150, 104, 70), (x + dx, r.bottom - 10, 7, 2))
                pygame.draw.line(baja, px.K, (x + dx + 1, r.bottom - 8), (x + dx + 1, r.bottom - 6))
                pygame.draw.line(baja, px.K, (x + dx + 5, r.bottom - 8), (x + dx + 5, r.bottom - 6))
        elif escenario == "hangar":
            pygame.draw.polygon(baja, px.PLATA, [(x + 6, r.bottom - 6), (x + 20, r.bottom - 6), (x + 16, r.bottom - 11), (x + 9, r.bottom - 11)])
            pygame.draw.line(baja, px.AGUA, (x + 11, r.bottom - 10), (x + 14, r.bottom - 10))
            for k in range(0, r.w, 4):
                baja.set_at((x + k, r.bottom - 6), px.AMARILLO)
        elif escenario == "invernadero":
            for k in range(4):
                mx = x + 3 + k * 6
                pygame.draw.rect(baja, px.NARANJA, (mx, r.bottom - 8, 4, 3))
                alto = 3 + int((math.sin(t + k) + 1) * 1)
                pygame.draw.line(baja, px.LIMA if k % 2 else px.VERDE, (mx + 1, r.bottom - 9), (mx + 1, r.bottom - 9 - alto))
        elif escenario == "taller":
            for gx, gy, gr in ((x + 8, y + 14, 4), (x + 15, y + 19, 3)):
                pygame.draw.circle(baja, px.PLATA, (gx, gy), gr)
                pygame.draw.circle(baja, px.GRIS, (gx, gy), gr - 1)
                a = t * (2 if gr == 4 else -3)
                baja.set_at((int(gx + math.cos(a) * (gr - 1)), int(gy + math.sin(a) * (gr - 1))), px.K)
            if int(t * 8) % 5 == 0:
                baja.set_at((x + 20, r.bottom - 9), px.AMARILLO)
        elif escenario == "almacen":
            for k, (cx, fila) in enumerate(((x + 3, 0), (x + 11, 0), (x + 7, 1), (x + 19, 0))):
                color = (px.NARANJA, px.AMARILLO, (180, 120, 70), px.NARANJA)[k]
                caja = pygame.Rect(cx, r.bottom - 11 - fila * 6, 7, 6)
                pygame.draw.rect(baja, px.K, caja)
                pygame.draw.rect(baja, color, caja.inflate(-2, -2))
        elif escenario == "comunicaciones":
            pantalla = pygame.Rect(x + 4, y + 22, 14, 7)
            pygame.draw.rect(baja, px.K, pantalla.inflate(2, 2))
            pygame.draw.rect(baja, (10, 30, 30), pantalla)
            for k in range(pantalla.w):
                baja.set_at((pantalla.x + k, pantalla.centery + int(math.sin(t * 6 + k * 0.8) * 2)), px.LIMA)
            pygame.draw.line(baja, px.GRIS, (x + 29, y + 12), (x + 29, y + 20))
            pygame.draw.ellipse(baja, px.PLATA, (x + 24, y + 10, 10, 4))
        elif escenario == "laboratorio":
            for k in range(3):
                fx = x + 4 + k * 6
                pygame.draw.rect(baja, px.K, (fx, r.bottom - 10, 4, 5))
                pygame.draw.rect(baja, (px.LIMA, px.AGUA, px.NARANJA)[k], (fx + 1, r.bottom - 8, 2, 2))
                baja.set_at((fx + 1 + k % 2, r.bottom - 11 - int((t * 6 + k * 2) % 4)), px.BLANCO)
        elif escenario == "cuarentena":
            for k in range(0, r.w, 4):
                pygame.draw.line(baja, px.ROJO, (x + k, r.bottom - 6), (x + k + 2, r.bottom - 6))
            pygame.draw.rect(baja, px.ROJO if int(t * 3) % 2 else px.PURPURA, (x + 6, y + 10, 3, 2))
            capa = pygame.Surface(r.size, pygame.SRCALPHA)
            capa.fill((177, 62, 83, int(30 + 20 * math.sin(t * 4))))
            baja.blit(capa, r.topleft)
        elif escenario == "oscuridad":
            capa = pygame.Surface(r.size, pygame.SRCALPHA)
            capa.fill((4, 4, 10, 150))
            baja.blit(capa, r.topleft)
            if (t * 7) % 9 < 0.4:
                pygame.draw.rect(baja, px.AMARILLO, (r.centerx - 4, y + 2, 8, 1))
        elif escenario == "reactor":
            centro = (x + 12, y + 17)
            pulso = 0.5 + 0.5 * math.sin(t * 3)
            for radio, color in ((7, px.K), (6, px.PURPURA), (4, px.ROJO), (3, px.NARANJA), (1, px.AMARILLO)):
                pygame.draw.circle(baja, color, centro, radio + (1 if radio < 5 and pulso > 0.5 else 0))

    def _exterior(self, baja: pygame.Surface, r: pygame.Rect) -> None:
        """Fuera de la estación: una pasarela que sale de la esclusa, con el planeta debajo."""
        centro = (r.centerx + 18, MAPA_ALTO + 36)
        pygame.draw.circle(baja, px.AZUL, centro, 48)
        pygame.draw.circle(baja, px.VERDE, (centro[0] - 18, MAPA_ALTO - 4), 7)
        pygame.draw.circle(baja, px.CELESTE, centro, 48, 1)
        pygame.draw.circle(baja, px.PLATA, (r.right - 14, r.y + 8), 4)   # la luna
        pygame.draw.circle(baja, px.GRIS, (r.right - 13, r.y + 9), 1)
        pygame.draw.rect(baja, px.K, (r.x - 1, r.bottom - 6, r.w + 2, 6))
        pygame.draw.rect(baja, px.GRAFITO, (r.x, r.bottom - 5, r.w, 4))
        pygame.draw.line(baja, px.GRIS, (r.x, r.bottom - 5), (r.right - 1, r.bottom - 5))
        for x in range(r.x + 4, r.right, 10):
            pygame.draw.line(baja, px.GRIS, (x, r.bottom - 5), (x, r.bottom - 11))
            baja.set_at((x, r.bottom - 12), px.ROJO if (self.t * 2 + x) % 3 < 1.5 else px.PURPURA)
        pygame.draw.line(baja, px.GRIS, (r.x + 2, r.bottom - 10), (r.right - 3, r.bottom - 10))

    def _dibujar_robot(self, baja: pygame.Surface) -> None:
        estado = self.estado_robot
        img = robot_mini(estado, self.t)
        if self.mira < 0 and estado != "subir":
            img = pygame.transform.flip(img, True, False)
        x, y = self.robot
        bote = -1 if estado == "quieto" and int(self.t * 2) % 2 else 0
        baja.blit(img, (int(x) - 4, int(y) - 11 + bote))

    def _rotulo(self, s: pygame.Surface, i: int) -> None:
        """La placa de cada sala (A, 1…10) y, de la elegida o la que está bajo el ratón, el nombre."""
        r = sala_rect(i)
        abierta = self._abierta(i)
        numero = px.letra(12, "titulo").render("A" if i == 0 else str(i), False, px.BLANCO if abierta else px.GRIS)
        placa = numero.get_rect(topleft=(MAPA.x + r.x * px.ESCALA + 8, MAPA.y + r.y * px.ESCALA + 10)).inflate(8, 4)
        pygame.draw.rect(s, px.AMARILLO if i == 0 else px.K, placa)
        s.blit(px.letra(12, "titulo").render("A", False, px.K) if i == 0 else numero, numero.get_rect(center=placa.center))
        if i in (self.encima_sala, self.sala) and not (i == self.sala and self.encima_sala not in (-1, i)):
            texto = "Academia · desde cero" if i == 0 else NOMBRES[i]
            if self._sector_de(i) is None:
                texto += " · próximamente"
            elif not abierta:
                texto += " · cerrada"
            img = px.letra(20).render(texto, False, px.BLANCO if abierta else px.PLATA)
            caja = img.get_rect(midtop=(MAPA.x + r.centerx * px.ESCALA, MAPA.y + r.bottom * px.ESCALA + 4)).inflate(12, 4)
            caja.clamp_ip(MAPA)
            pygame.draw.rect(s, px.K, caja)
            s.blit(img, img.get_rect(center=caja.center))

    # El panel de la sala

    def _panel(self, s: pygame.Surface) -> None:
        panel = PANEL
        px.marco(s, panel, (18, 22, 40))
        self.filas = []
        if self.sala == 0:
            return self._panel_academia(s)
        if self.sector >= len(self.app.sectores):
            return
        sector = self.app.sectores[self.sector]
        progreso = self.app.progreso
        x = panel.x + 18
        px.texto_con_sombra(s, f"SECTOR {sector.numero} · {PLAN[self.sector].upper()}", px.letra(12, "titulo"), px.AGUA, (x, panel.y + 14))
        px.texto_con_sombra(s, sector.nombre, px.letra(32), px.BLANCO, (x, panel.y + 32))
        y = panel.y + 66
        lineas = _partir(sector.descripcion, px.letra(20), panel.w - 36)
        if len(lineas) > 2:
            lineas = [lineas[0], _cortar(lineas[1] + " " + lineas[2], px.letra(20), panel.w - 36)]
        for linea in lineas:
            s.blit(px.letra(20).render(linea, False, px.PLATA), (x, y))
            y += 19
        y = self._tarjeta_jefe(s, pygame.Rect(panel.x + 12, panel.y + 110, panel.w - 24, 92)) + 10
        alto = 52
        for i, ticket in enumerate(sector.tickets):
            fila = pygame.Rect(panel.x + 12, y, panel.w - 24, alto - 4)
            self.filas.append(fila)
            abierto = progreso.abierto(sector, i)
            ganadas = progreso.estrellas(ticket)
            es_jefe = i == len(sector.tickets) - 1
            fondo = (30, 36, 60) if self.encima_ticket == i and abierto else (22, 26, 46)
            pygame.draw.rect(s, px.K, fila.inflate(2, 2))
            pygame.draw.rect(s, fondo, fila)
            color = COLOR_TIPO.get(ticket.tipo, CIAN)
            color = _a_paleta(color) if abierto else px.GRAFITO
            pygame.draw.rect(s, color, (fila.x, fila.y, 5, fila.h))
            px.texto_con_sombra(s, ticket.id, px.letra(12, "titulo"), px.PLATA if abierto else px.GRIS, (fila.x + 14, fila.y + 6))
            tipo = NOMBRE_TIPO.get(ticket.tipo, ticket.tipo.upper())
            etiqueta = px.letra(18).render(tipo, False, px.BLANCO if abierto else px.GRIS)
            caja = pygame.Rect(fila.x + 96, fila.y + 5, etiqueta.get_width() + 10, 16)
            pygame.draw.rect(s, color, caja)
            s.blit(etiqueta, etiqueta.get_rect(center=caja.center))
            if es_jefe:
                jefe_txt = px.letra(12, "titulo").render("JEFE", False, px.AMARILLO if abierto else px.GRIS)
                jcaja = pygame.Rect(caja.right + 8, fila.y + 5, jefe_txt.get_width() + 10, 16)
                pygame.draw.rect(s, px.ROJO if abierto else px.GRAFITO, jcaja)
                s.blit(jefe_txt, jefe_txt.get_rect(center=jcaja.center))
            titulo = _cortar(ticket.titulo, px.letra(24), fila.w - 120)
            s.blit(px.letra(24).render(titulo, False, px.BLANCO if abierto else px.GRIS), (fila.x + 14, fila.y + 22))
            if abierto:
                for k in range(3):
                    _estrella(s, (fila.right - 70 + k * 24, fila.centery), 9, px.AMARILLO if k < ganadas else px.GRAFITO)
            else:
                _candado(s, fila.right - 36, fila.centery - 8, 2)
            y += alto

    def _tarjeta_jefe(self, s: pygame.Surface, r: pygame.Rect) -> int:
        i = self.sector
        ficha = JEFES.get(i + 1)
        if not ficha:
            return r.y
        vencido = self._jefe_vencido(i + 1)
        pygame.draw.rect(s, px.K, r.inflate(2, 2))
        pygame.draw.rect(s, (30, 18, 34) if not vencido else (18, 34, 30), r)
        img = jefe(ficha, self.t, 1, 0.0, False, 0.2 + 0.2 * math.sin(self.t * 3))
        escala = min(2.0, (r.h - 12) / img.get_height(), 120 / img.get_width())
        img = pygame.transform.scale(img, (int(img.get_width() * escala), int(img.get_height() * escala)))
        if vencido:
            img = pygame.mask.from_surface(img).to_surface(setcolor=(*px.GRAFITO, 255), unsetcolor=(0, 0, 0, 0))
        zona = pygame.Rect(r.x + 6, r.y + 6, 124, r.h - 12)
        s.blit(img, img.get_rect(midbottom=(zona.centerx, zona.bottom)))
        x = zona.right + 12
        px.texto_con_sombra(s, "JEFE DEL SECTOR", px.letra(12, "titulo"), px.ROJO if not vencido else px.VERDE, (x, r.y + 10))
        px.texto_con_sombra(s, ficha.nombre, px.letra(28), px.BLANCO, (x, r.y + 26))
        if vencido:
            estado = "Derrotado. El sector es tuyo."
        elif self.app.progreso.estrellas(self.app.sectores[i].tickets[-1]):
            estado = "Tocado: le quedan trozos escondidos."
        else:
            estado = f"{ficha.lema}. Te espera en el último ticket."
        for k, linea in enumerate(_partir(estado, px.letra(20), r.right - x - 10)[:2]):
            s.blit(px.letra(20).render(linea, False, px.PLATA), (x, r.y + 52 + k * 18))
        return r.bottom

    def _panel_academia(self, s: pygame.Surface) -> None:
        """Las lecciones por bloques, en dos columnas, y la salida al sector 1 para quien ya sabe."""
        academia, progreso, panel = self.app.academia, self.app.progreso, PANEL
        x = panel.x + 18
        hechas = sum(1 for t in academia.tickets if progreso.estrellas(t))
        px.texto_con_sombra(s, "ACADEMIA · PARA EMPEZAR DE CERO", px.letra(12, "titulo"), px.AMARILLO, (x, panel.y + 14))
        px.texto_con_sombra(s, "Aprende a programar", px.letra(32), px.BLANCO, (x, panel.y + 32))
        cuenta = px.letra(22).render(f"{hechas}/{len(academia.tickets)} lecciones", False, px.VERDE if hechas == len(academia.tickets) else px.PLATA)
        s.blit(cuenta, (panel.right - 18 - cuenta.get_width(), panel.y + 40))
        y = panel.y + 68
        for linea in _partir(academia.descripcion, px.letra(20), panel.w - 36)[:2]:
            s.blit(px.letra(20).render(linea, False, px.PLATA), (x, y))
            y += 19
        aviso = pygame.Rect(panel.x + 12, panel.y + 112, panel.w - 24, 30)
        pygame.draw.rect(s, px.K, aviso.inflate(2, 2))
        pygame.draw.rect(s, (24, 40, 44), aviso)
        texto = _cortar("¿Ya sabes programar? Pasa a la sala 1 con la flecha derecha.", px.letra(20), aviso.w - 20)
        s.blit(px.letra(20).render(texto, False, px.AGUA), (aviso.x + 10, aviso.y + 5))
        siguiente = next((i for i, t in enumerate(academia.tickets) if progreso.abierto(academia, i) and not progreso.estrellas(t)), None)
        ancho = (panel.w - 24 - 12) // 2
        alto = 33
        indice = 0
        for b, nombre in enumerate(academia.bloques):
            col, fila = divmod(b, 2)
            bx = panel.x + 12 + col * (ancho + 12)
            by = panel.y + 156 + fila * (24 + 6 * alto + 14)
            lecciones = academia.del_bloque(b + 1)
            listas = sum(1 for t in lecciones if progreso.estrellas(t))
            px.texto_con_sombra(s, f"{b + 1} · {nombre.upper()}", px.letra(12, "titulo"), px.VERDE if listas == len(lecciones) else px.AMARILLO,
                                (bx, by))
            for k, ticket in enumerate(lecciones):
                fila_r = pygame.Rect(bx, by + 22 + k * alto, ancho, alto - 4)
                self.filas.append(fila_r)
                abierta = progreso.abierto(academia, indice)
                ganadas = progreso.estrellas(ticket)
                es_la_siguiente = indice == siguiente
                fondo = (30, 36, 60) if self.encima_ticket == indice and abierta else (22, 26, 46)
                pygame.draw.rect(s, px.AMARILLO if es_la_siguiente and int(self.t * 2) % 2 else px.K, fila_r.inflate(2, 2), 0 if not es_la_siguiente else 2)
                pygame.draw.rect(s, fondo, fila_r)
                pygame.draw.rect(s, px.VERDE if ganadas else (px.AZUL if abierta else px.GRAFITO), (fila_r.x, fila_r.y, 4, fila_r.h))
                numero = px.letra(12, "titulo").render(ticket.id.removeprefix("ACA-"), False, px.PLATA if abierta else px.GRIS)
                s.blit(numero, (fila_r.x + 10, fila_r.y + 9))
                titulo = _cortar(ticket.titulo, px.letra(22), fila_r.w - 50 - 56)
                s.blit(px.letra(22).render(titulo, False, px.BLANCO if abierta else px.GRIS), (fila_r.x + 50, fila_r.y + 4))
                if abierta:
                    for e in range(3):
                        _estrella(s, (fila_r.right - 48 + e * 17, fila_r.centery), 7, px.AMARILLO if e < ganadas else px.GRAFITO)
                else:
                    _candado(s, fila_r.right - 30, fila_r.centery - 9, 2)
                indice += 1


def _candado(s: pygame.Surface, x: int, y: int, escala: int = 1) -> None:
    e = escala
    pygame.draw.rect(s, px.K, (x - e, y + 3 * e, 9 * e, 7 * e))
    pygame.draw.rect(s, px.AMARILLO, (x, y + 4 * e, 7 * e, 5 * e))
    pygame.draw.rect(s, px.K, (x + 3 * e, y + 5 * e, e, 2 * e))
    pygame.draw.rect(s, px.K, (x, y - e, 7 * e, 5 * e), e)
    pygame.draw.rect(s, px.PLATA, (x + e, y, 5 * e, 4 * e), e)


def _estrella(s: pygame.Surface, centro: tuple[int, int], radio: int, color: tuple) -> None:
    cx, cy = centro
    puntos = []
    for i in range(10):
        angulo = -math.pi / 2 + i * math.pi / 5
        rr = radio if i % 2 == 0 else radio * 0.45
        puntos.append((round(cx + rr * math.cos(angulo)), round(cy + rr * math.sin(angulo))))
    pygame.draw.polygon(s, px.K, [(x + 2, y + 2) for x, y in puntos])
    pygame.draw.polygon(s, color, puntos)
    pygame.draw.polygon(s, px.K, puntos, 2)


def _a_paleta(color: tuple) -> tuple:
    """El color de un tipo de ticket, llevado al más cercano de la paleta del pixel art."""
    paleta = (px.ROJO, px.AZUL, px.PURPURA, px.VERDE, px.NARANJA, px.VERDEAZUL)
    return min(paleta, key=lambda c: sum((a - b) ** 2 for a, b in zip(c, color)))


def _partir(texto: str, fuente_: pygame.font.Font, ancho: int) -> list[str]:
    lineas, actual = [], ""
    for palabra in texto.split():
        prueba = f"{actual} {palabra}".strip()
        if fuente_.size(prueba)[0] <= ancho or not actual:
            actual = prueba
        else:
            lineas.append(actual)
            actual = palabra
    return lineas + ([actual] if actual else [])


def _cortar(texto: str, fuente_: pygame.font.Font, ancho: int) -> str:
    if fuente_.size(texto)[0] <= ancho:
        return texto
    while texto and fuente_.size(texto + "…")[0] > ancho:
        texto = texto[:-1]
    return texto + "…"


def barra_superior(app, s: pygame.Surface, t: float) -> None:
    """La barra de arriba de la práctica: rango, racha y estrellas."""
    p = app.progreso
    pygame.draw.rect(s, (*SUPERFICIE,), (0, 0, ANCHO, 64))
    pygame.draw.line(s, LINEA, (0, 64), (ANCHO, 64))
    titulo = fuente(26, True).render("ÓRBITA", True, TEXTO)
    s.blit(titulo, (28, 16))
    brillo(s, (28 + titulo.get_width() + 18, 32), 14, CIAN, 0.8 + 0.2 * math.sin(t * 3))
    pygame.draw.circle(s, CIAN, (28 + titulo.get_width() + 18, 32), 5)
    nombre, minimo, siguiente = rango(p.xp)
    x = 470
    s.blit(fuente(14).render("Rango", True, TENUE), (x, 10))
    s.blit(fuente(18, True).render(nombre, True, TEXTO), (x, 28))
    inicio = x + max(210, fuente(18, True).size(nombre)[0] + 28)
    barra = pygame.Rect(inicio, 30, x + 470 - inicio, 10)
    pygame.draw.rect(s, ELEVADA, barra, border_radius=5)
    progreso_rango = 1.0 if siguiente is None else (app.xp_mostrada - minimo) / max(1, siguiente - minimo)
    lleno = barra.copy()
    lleno.w = max(10, int(barra.w * max(0.0, min(1.0, progreso_rango))))
    pygame.draw.rect(s, CIAN, lleno, border_radius=5)
    brillo(s, lleno.midright, 16, CIAN, 0.9)
    texto_xp = f"{int(app.xp_mostrada)} XP" + (f" / {siguiente}" if siguiente else "")
    s.blit(fuente(13).render(texto_xp, True, TENUE), (barra.x, 10))
    racha = p.racha_vigente()
    estrellas = sum(p.estrellas(tk) for sec in app.sectores for tk in sec.tickets)
    fx = ANCHO - 250
    llama(s, fx, 46, 26, bool(racha), t)
    s.blit(fuente(18, True).render(f"{racha}", True, AMBAR if racha else TENUE), (fx + 18, 20))
    s.blit(fuente(13).render("días seguidos", True, TENUE), (fx + 44, 24))
    estrella(s, (ANCHO - 70, 32), 11, AMBAR)
    s.blit(fuente(18, True).render(str(estrellas), True, TEXTO), (ANCHO - 52, 20))
