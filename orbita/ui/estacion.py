import math
from datetime import date

import pygame

from ..progreso import rango
from .tema import (
    ALTO, AMBAR, ANCHO, CIAN, COLOR_TIPO, ELEVADA, LINEA, MORADO, NOMBRE_TIPO, SUPERFICIE, TENUE, TEXTO, VERDE,
    brillo, caja, cortar, estrella, fuente, llama, mezclar, partir,
)
from .widgets import Boton, etiqueta

PLAN = ["Arranque", "Bucles y listas", "Funciones y errores", "Diccionarios y JSON", "Archivos y texto",
        "Clases", "Pruebas", "Depuración", "Rendimiento", "Proyecto final"]
CENTRO = (360, 440)
RADIO = 238


def barra_superior(app, s: pygame.Surface, t: float) -> None:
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


class Estacion:
    def __init__(self, app) -> None:
        self.app = app
        self.t = 0.0
        self.sector = 0
        self.encima_ticket = -1
        self.encima_sector = -1
        self.filas: list[pygame.Rect] = []
        self.boton_practica = Boton("Práctica", pygame.Rect(196, 14, 128, 36), app.ir_a_practica, "secundario", 14)

    def salir(self) -> None:
        pass

    def _posicion(self, i: int) -> tuple[float, float]:
        angulo = -math.pi / 2 + i * math.tau / len(PLAN)
        return CENTRO[0] + RADIO * math.cos(angulo), CENTRO[1] + RADIO * math.sin(angulo)

    def _sector_abierto(self, i: int) -> bool:
        sectores = self.app.sectores
        if i >= len(sectores):
            return False
        return i == 0 or all(self.app.progreso.estrellas(t) > 0 for t in sectores[i - 1].tickets)

    def evento(self, e: pygame.event.Event) -> None:
        if self.boton_practica.evento(e, self.app.sonidos):
            return
        if e.type == pygame.KEYDOWN and e.key == pygame.K_p:
            self.app.ir_a_practica()
            return
        if e.type == pygame.MOUSEMOTION:
            self.encima_ticket = next((i for i, r in enumerate(self.filas) if r.collidepoint(e.pos)), -1)
            self.encima_sector = next((i for i in range(len(PLAN)) if math.dist(e.pos, self._posicion(i)) < 36), -1)
        if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
            for i in range(len(PLAN)):
                if math.dist(e.pos, self._posicion(i)) < 36 and self._sector_abierto(i):
                    self.sector = i
                    self.app.sonidos.sonar("clic")
            for i, r in enumerate(self.filas):
                if r.collidepoint(e.pos) and self.app.progreso.abierto(self.app.sectores[self.sector], i):
                    self.app.sonidos.sonar("clic")
                    self.app.abrir_ticket(self.app.sectores[self.sector].tickets[i])
        if e.type == pygame.KEYDOWN and e.key == pygame.K_RETURN:
            sector = self.app.sectores[self.sector]
            pendiente = next((t for i, t in enumerate(sector.tickets) if self.app.progreso.abierto(sector, i) and not self.app.progreso.estrellas(t)), None)
            if pendiente:
                self.app.abrir_ticket(pendiente)

    def actualizar(self, dt: float) -> None:
        self.t += dt

    def dibujar(self, s: pygame.Surface, dt: float) -> None:
        barra_superior(self.app, s, self.t)
        self.boton_practica.dibujar(s)
        if not self.app.progreso.ejercicios.get(f"DIA-{date.today():%Y%m%d}", {}).get("estrellas"):
            r = self.boton_practica.rect
            brillo(s, (r.right - 8, r.y + 8), 12, AMBAR, 0.6 + 0.3 * math.sin(self.t * 4))
            pygame.draw.circle(s, AMBAR, (r.right - 8, r.y + 8), 4)
        self._estacion(s)
        self._lista(s)
        pista = fuente(13).render("Elige un ticket. Se abre en VS Code y Órbita ejecuta sus pruebas cada vez que guardas.  ·  Intro: el siguiente pendiente  ·  P: práctica", True, TENUE)
        s.blit(pista, (28, ALTO - 30))

    def _estacion(self, s: pygame.Surface) -> None:
        cx, cy = CENTRO
        for k in range(3):
            radio = RADIO + 40 - k * 4
            pygame.draw.circle(s, mezclar((10, 16, 28), LINEA, 0.4), (cx, cy), radio, 1)
        for i in range(64):
            angulo = self.t * 0.15 + i * math.tau / 64
            if i % 2 == 0:
                a = (cx + (RADIO + 20) * math.cos(angulo), cy + (RADIO + 20) * math.sin(angulo))
                b = (cx + (RADIO + 20) * math.cos(angulo + 0.05), cy + (RADIO + 20) * math.sin(angulo + 0.05))
                pygame.draw.line(s, LINEA, a, b, 2)
        for i in range(len(PLAN)):
            x, y = self._posicion(i)
            abierto = self._sector_abierto(i)
            pygame.draw.line(s, mezclar(LINEA, CIAN, 0.5) if abierto else LINEA, (cx, cy), (x, y), 2 if abierto else 1)
        brillo(s, (cx, cy), 120, CIAN, 0.5 + 0.15 * math.sin(self.t * 2))
        pygame.draw.circle(s, SUPERFICIE, (cx, cy), 78)
        pygame.draw.circle(s, mezclar(CIAN, MORADO, 0.5 + 0.5 * math.sin(self.t)), (cx, cy), 78, 2)
        sector = self.app.sectores[self.sector] if self.sector < len(self.app.sectores) else None
        hechos = sum(1 for t in sector.tickets if self.app.progreso.estrellas(t)) if sector else 0
        total = len(sector.tickets) if sector else 1
        pygame.draw.arc(s, VERDE, (cx - 70, cy - 70, 140, 140), math.pi / 2 - math.tau * hechos / total, math.pi / 2, 5)
        uno = fuente(14).render(f"SECTOR {self.sector + 1}", True, TENUE)
        dos = fuente(18, True).render(PLAN[self.sector], True, TEXTO)
        tres = fuente(14).render(f"{hechos}/{total} reparados", True, VERDE if hechos == total else TENUE)
        s.blit(uno, uno.get_rect(center=(cx, cy - 22)))
        s.blit(dos, dos.get_rect(center=(cx, cy + 2)))
        s.blit(tres, tres.get_rect(center=(cx, cy + 26)))
        for i, nombre in enumerate(PLAN):
            x, y = self._posicion(i)
            abierto = self._sector_abierto(i)
            elegido = i == self.sector
            if abierto:
                brillo(s, (int(x), int(y)), 60 if elegido else 44, CIAN if elegido else AZUL_SUAVE, 0.9 if elegido else 0.5)
            pygame.draw.circle(s, ELEVADA if abierto else SUPERFICIE, (x, y), 30)
            pygame.draw.circle(s, CIAN if elegido else (mezclar(LINEA, CIAN, 0.6) if abierto else LINEA), (x, y), 30, 2)
            numero = fuente(18, True).render(str(i + 1), True, TEXTO if abierto else TENUE)
            s.blit(numero, numero.get_rect(center=(x, y)))
            if not abierto:
                candado = pygame.Rect(0, 0, 12, 9)
                candado.center = (int(x) + 18, int(y) + 18)
                pygame.draw.rect(s, TENUE, candado, border_radius=2)
                pygame.draw.arc(s, TENUE, (candado.x + 2, candado.y - 7, 8, 12), 0, math.pi, 2)
            if self.encima_sector == i or elegido:
                texto = nombre if i < len(self.app.sectores) else f"{nombre} · próximamente"
                etiqueta_img = fuente(13, True).render(texto, True, TEXTO if abierto else TENUE)
                destino = etiqueta_img.get_rect(center=(x, y + 46))
                fondo = destino.inflate(14, 8)
                pygame.draw.rect(s, SUPERFICIE, fondo, border_radius=8)
                s.blit(etiqueta_img, destino)

    def _lista(self, s: pygame.Surface) -> None:
        panel = pygame.Rect(720, 88, ANCHO - 744, ALTO - 136)
        caja(s, panel, SUPERFICIE, LINEA, 16)
        if self.sector >= len(self.app.sectores):
            return
        sector = self.app.sectores[self.sector]
        s.blit(fuente(13, True).render(f"SECTOR {sector.numero}", True, CIAN), (panel.x + 24, panel.y + 20))
        s.blit(fuente(24, True).render(sector.nombre, True, TEXTO), (panel.x + 24, panel.y + 40))
        y = panel.y + 76
        for linea in partir(sector.descripcion, fuente(14), panel.w - 48)[:3]:
            s.blit(fuente(14).render(linea, True, TENUE), (panel.x + 24, y))
            y += 20
        y += 14
        self.filas = []
        for i, ticket in enumerate(sector.tickets):
            fila = pygame.Rect(panel.x + 16, y, panel.w - 32, 56)
            self.filas.append(fila)
            abierto = self.app.progreso.abierto(sector, i)
            ganadas = self.app.progreso.estrellas(ticket)
            if self.encima_ticket == i and abierto:
                pygame.draw.rect(s, ELEVADA, fila, border_radius=12)
                pygame.draw.rect(s, mezclar(LINEA, CIAN, 0.6), fila, 1, border_radius=12)
            color = COLOR_TIPO.get(ticket.tipo, CIAN)
            pygame.draw.rect(s, color if abierto else LINEA, (fila.x + 8, fila.y + 10, 4, fila.h - 20), border_radius=2)
            s.blit(fuente(12, True, True).render(ticket.id, True, TENUE), (fila.x + 22, fila.y + 8))
            etiqueta(s, NOMBRE_TIPO.get(ticket.tipo, ticket.tipo.upper()), fila.x + 96, fila.y + 5, color if abierto else TENUE, 11)
            titulo = cortar(ticket.titulo, fuente(16, True), fila.w - 140)
            s.blit(fuente(16, True).render(titulo, True, TEXTO if abierto else TENUE), (fila.x + 22, fila.y + 28))
            if abierto:
                for k in range(3):
                    estrella(s, (fila.right - 74 + k * 24, fila.y + 28), 9, AMBAR if k < ganadas else LINEA, k < ganadas)
            else:
                candado = pygame.Rect(fila.right - 40, fila.y + 27, 16, 12)
                pygame.draw.rect(s, TENUE, candado, border_radius=3)
                pygame.draw.arc(s, TENUE, (candado.x + 3, candado.y - 9, 10, 16), 0, math.pi, 2)
            y += 60


AZUL_SUAVE = (91, 157, 251)
