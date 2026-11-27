import math
from datetime import date

import pygame

from .. import generador, practica
from .estacion import barra_superior
from .tema import (
    ALTO, AMBAR, ANCHO, CIAN, COLOR_TIPO, ELEVADA, LINEA, MORADO, NOMBRE_TIPO, SUPERFICIE, TENUE, TEXTO, VERDE,
    brillo, caja, cortar, estrella, fuente, mezclar,
)
from .widgets import Boton, etiqueta

DIAS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre",
         "noviembre", "diciembre"]
NOMBRE_CORTO_MODO = {"dia": "DÍA", "generado": "PRÁCTICA", "repaso": "REPASO", "ticket": "TICKET"}
COLOR_MODO = {"dia": AMBAR, "generado": CIAN, "repaso": MORADO, "ticket": VERDE}


def fecha_larga(d: date) -> str:
    return f"{DIAS[d.weekday()]} {d.day} de {MESES[d.month - 1]}"


def reloj(segundos: float) -> str:
    return f"{int(segundos // 60)}:{int(segundos % 60):02d}"


class PantallaPractica:
    def __init__(self, app, hoy: date | None = None) -> None:
        self.app = app
        self.hoy = hoy or date.today()
        self.t = 0.0
        p = app.progreso
        sectores = app.sectores
        abiertos = practica.temas_abiertos(sectores, self._sector_abierto)
        ident = f"DIA-{self.hoy:%Y%m%d}"
        self.dia = practica.reto_del_dia(self.hoy, abiertos, p.ejercicios.get(ident))
        self.dominio = practica.dominio(sectores, p.tickets, p.historial)
        con_ejercicios = generador.temas_con_ejercicios()
        self.temas = [t for t in con_ejercicios if t in abiertos] or con_ejercicios[:2]
        flojos = sorted((self.dominio[t][0], t) for t in self.temas if t in self.dominio)
        self.flojo = flojos[0][1] if flojos and flojos[0][0] < 0.75 else None
        self.tema = self.flojo or self.temas[0]
        self.repasar = practica.para_repasar(sectores, p.tickets, 4)
        self.pendiente = self._pendiente()
        self.chips: list[tuple[pygame.Rect, str]] = []
        self.filas: list[tuple[pygame.Rect, object]] = []
        self.encima = None
        hecho = p.estrellas(self.dia.ticket)
        self.botones = [
            Boton("Empezar el reto" if not hecho else ("Mejorarlo" if hecho < 3 else "Repetirlo"),
                  pygame.Rect(416, 214, 184, 46), lambda: app.abrir_sesion(self.dia), "primario" if hecho < 3 else "secundario"),
            Boton("Generar ejercicio", pygame.Rect(416, 450, 184, 46), self.generar, "primario"),
            Boton("‹ Estación", pygame.Rect(24, ALTO - 54, 130, 40), app.ir_a_estacion, "secundario", 14),
        ]
        if self.pendiente:
            sesion = self.pendiente
            self.botones.append(Boton("Seguir el de antes", pygame.Rect(232, 450, 172, 46), lambda: app.abrir_sesion(sesion)))

    def _sector_abierto(self, i: int) -> bool:
        sectores = self.app.sectores
        return i == 0 or all(self.app.progreso.estrellas(t) > 0 for t in sectores[i - 1].tickets)

    def _pendiente(self) -> practica.Sesion | None:
        """El último ejercicio generado que se dejó sin terminar."""
        for ident, datos in reversed(list(self.app.progreso.ejercicios.items())):
            if datos.get("modo") == "generado":
                if datos.get("estrellas"):
                    return None
                return practica.reabrir(ident, datos, self.app.sectores)
        return None

    def generar(self) -> None:
        self.app.abrir_sesion(practica.nuevo_ejercicio(self.tema))

    def salir(self) -> None:
        pass

    def evento(self, e: pygame.event.Event) -> None:
        for b in self.botones:
            if b.evento(e, self.app.sonidos):
                return
        if e.type == pygame.MOUSEMOTION:
            self.encima = next((r for r, _ in self.chips + self.filas if r.collidepoint(e.pos)), None)
        if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
            for r, tema in self.chips:
                if r.collidepoint(e.pos):
                    self.tema = tema
                    self.app.sonidos.sonar("clic")
            for r, (ticket, tema, _) in self.filas:
                if r.collidepoint(e.pos):
                    self.app.sonidos.sonar("clic")
                    self.app.abrir_sesion(practica.repaso(ticket, tema, self.hoy))
                    return
        if e.type == pygame.KEYDOWN:
            if e.key == pygame.K_ESCAPE:
                self.app.ir_a_estacion()
            elif e.key == pygame.K_d:
                self.app.abrir_sesion(self.dia)
            elif e.key == pygame.K_g:
                self.generar()

    def actualizar(self, dt: float) -> None:
        self.t += dt

    def dibujar(self, s: pygame.Surface, dt: float) -> None:
        barra_superior(self.app, s, self.t)
        self._reto(s, pygame.Rect(24, 84, 600, 196))
        self._generador(s, pygame.Rect(24, 296, 600, 216))
        self._repaso(s, pygame.Rect(24, 528, 600, 208))
        self._dominio(s, pygame.Rect(648, 84, 608, 404))
        self._ultimos(s, pygame.Rect(648, 504, 608, 232))
        for b in self.botones:
            b.dibujar(s)
        pista = fuente(13).render("D: reto del día  ·  G: generar  ·  Esc: estación", True, TENUE)
        s.blit(pista, (ANCHO - 24 - pista.get_width(), ALTO - 40))

    def _titulo(self, s: pygame.Surface, rect: pygame.Rect, texto: str, color=CIAN, detalle: str = "") -> int:
        s.blit(fuente(13, True).render(texto, True, color), (rect.x + 24, rect.y + 20))
        if detalle:
            img = fuente(13).render(detalle, True, TENUE)
            s.blit(img, (rect.right - 24 - img.get_width(), rect.y + 20))
        return rect.y + 46

    def _reto(self, s: pygame.Surface, rect: pygame.Rect) -> None:
        hecho = self.app.progreso.estrellas(self.dia.ticket)
        color = VERDE if hecho >= 2 else AMBAR
        brillo(s, (rect.x + 40, rect.y + 30), 90, color, 0.25 + 0.1 * math.sin(self.t * 2))
        caja(s, rect, SUPERFICIE, mezclar(LINEA, color, 0.5), 16)
        y = self._titulo(s, rect, "RETO DEL DÍA", AMBAR, fecha_larga(self.hoy))
        ticket = self.dia.ticket
        s.blit(fuente(22, True).render(cortar(ticket.titulo, fuente(22, True), rect.w - 48), True, TEXTO), (rect.x + 24, y))
        y += 40
        x = etiqueta(s, self.dia.tema, rect.x + 24, y, CIAN, 12).right + 8
        x = etiqueta(s, NOMBRE_TIPO.get(ticket.tipo, ticket.tipo.upper()), x, y, COLOR_TIPO.get(ticket.tipo, CIAN), 12).right + 8
        etiqueta(s, f"+{practica.XP_POR_MODO['dia']} XP", x, y, AMBAR, 12)
        y += 40
        if hecho:
            for k in range(3):
                estrella(s, (rect.x + 34 + k * 24, y + 10), 9, AMBAR if k < hecho else LINEA, k < hecho)
            segundos = self.app.progreso.ejercicios.get(ticket.id, {}).get("mejor_segundos", 0)
            s.blit(fuente(14).render(f"Hecho hoy en {reloj(segundos)}", True, TEXTO), (rect.x + 112, y + 2))
        else:
            racha = self.app.progreso.racha_vigente(self.hoy)
            texto = f"Hacerlo hoy mantiene tu racha de {racha} días" if racha else "Hazlo hoy y empieza una racha"
            s.blit(fuente(14).render(texto, True, TENUE), (rect.x + 24, y + 2))
            s.blit(fuente(13).render(f"Objetivo: {ticket.minutos} min", True, TENUE), (rect.x + 24, y + 24))

    def _generador(self, s: pygame.Surface, rect: pygame.Rect) -> None:
        caja(s, rect, SUPERFICIE, LINEA, 16)
        y = self._titulo(s, rect, "EJERCICIO NUEVO", CIAN, "uno distinto cada vez")
        s.blit(fuente(14).render("Elige un tema y Órbita te prepara un ejercicio con sus pruebas.", True, TENUE), (rect.x + 24, y))
        y += 32
        self.chips = []
        x = rect.x + 24
        for tema in self.temas:
            img = fuente(13, True).render(tema, True, TEXTO)
            chip = pygame.Rect(x, y, img.get_width() + 28, 32)
            if chip.right > rect.right - 24:
                x, y = rect.x + 24, y + 40
                chip.topleft = (x, y)
            elegido = tema == self.tema
            pygame.draw.rect(s, mezclar(ELEVADA, CIAN, 0.25) if elegido else (ELEVADA if self.encima == chip else SUPERFICIE), chip, border_radius=16)
            pygame.draw.rect(s, CIAN if elegido else LINEA, chip, 1, border_radius=16)
            s.blit(img, img.get_rect(center=chip.center))
            if tema == self.flojo:
                pygame.draw.circle(s, AMBAR, (chip.right - 7, chip.y + 7), 4)
            self.chips.append((chip, tema))
            x = chip.right + 8
        if self.flojo:
            pygame.draw.circle(s, AMBAR, (rect.x + 28, rect.bottom - 28), 4)
            img = fuente(12).render(f"{self.flojo}: es lo que más te cuesta ahora mismo", True, AMBAR)
            s.blit(img, (rect.x + 40, rect.bottom - 36))
        elif self.pendiente is None:
            img = fuente(12).render(f"{self._hechos_hoy()} ejercicios de práctica hoy", True, TENUE)
            s.blit(img, (rect.x + 24, rect.bottom - 36))

    def _hechos_hoy(self) -> int:
        hoy = self.hoy.isoformat()
        return sum(1 for h in self.app.progreso.historial if h.get("fecha") == hoy and h.get("modo") in practica.XP_POR_MODO)

    def _repaso(self, s: pygame.Surface, rect: pygame.Rect) -> None:
        caja(s, rect, SUPERFICIE, LINEA, 16)
        y = self._titulo(s, rect, "REPASAR DESDE CERO", MORADO, "los que peor te salieron")
        self.filas = []
        if not self.repasar:
            s.blit(fuente(14).render("Cuando termines tickets, aquí saldrán los que conviene repasar.", True, TENUE), (rect.x + 24, y + 4))
            return
        for ticket, tema, nota in self.repasar:
            fila = pygame.Rect(rect.x + 12, y - 4, rect.w - 24, 36)
            if self.encima == fila:
                pygame.draw.rect(s, ELEVADA, fila, border_radius=10)
            s.blit(fuente(12, True, True).render(ticket.id, True, TENUE), (fila.x + 12, fila.y + 10))
            titulo = cortar(ticket.titulo, fuente(14, True), fila.w - 200)
            s.blit(fuente(14, True).render(titulo, True, TEXTO), (fila.x + 92, fila.y + 8))
            ganadas = self.app.progreso.estrellas(ticket)
            for k in range(3):
                estrella(s, (fila.right - 66 + k * 20, fila.centery), 7, AMBAR if k < ganadas else LINEA, k < ganadas)
            self.filas.append((fila, (ticket, tema, nota)))
            y += 38

    def _dominio(self, s: pygame.Surface, rect: pygame.Rect) -> None:
        caja(s, rect, SUPERFICIE, LINEA, 16)
        y = self._titulo(s, rect, "LO QUE DOMINAS Y LO QUE TE CUESTA", VERDE)
        barra_x, barra_w = rect.x + 200, 170
        for tema in generador.TEMAS:
            nota, n = self.dominio.get(tema, (None, 0))
            s.blit(fuente(14, True).render(tema, True, TEXTO if n else TENUE), (rect.x + 24, y))
            fondo = pygame.Rect(barra_x, y + 5, barra_w, 10)
            pygame.draw.rect(s, ELEVADA, fondo, border_radius=5)
            if n:
                color = VERDE if nota >= 0.8 else (CIAN if nota >= 0.6 else AMBAR)
                lleno = fondo.copy()
                lleno.w = max(10, int(barra_w * nota))
                pygame.draw.rect(s, color, lleno, border_radius=5)
                s.blit(fuente(13, True).render(f"{round(nota * 100)} %", True, color), (fondo.right + 14, y))
                s.blit(fuente(12).render(f"{n} hechos", True, TENUE), (fondo.right + 64, y + 1))
                marca = ("dominas", VERDE) if n >= 2 and nota >= 0.8 else (("te cuesta", AMBAR) if nota < 0.6 else None)
                if marca:
                    ancho = fuente(11, True).size(marca[0])[0] + 16
                    etiqueta(s, marca[0], rect.right - 24 - ancho, y - 2, marca[1], 11)
            else:
                s.blit(fuente(12).render("sin hacer", True, TENUE), (fondo.right + 14, y + 1))
            y += 33

    def _ultimos(self, s: pygame.Surface, rect: pygame.Rect) -> None:
        caja(s, rect, SUPERFICIE, LINEA, 16)
        y = self._titulo(s, rect, "ÚLTIMOS EJERCICIOS", CIAN)
        historial = self.app.progreso.historial[-5:][::-1]
        if not historial:
            s.blit(fuente(14).render("Todavía no hay nada: el primero que termines sale aquí.", True, TENUE), (rect.x + 24, y + 4))
            return
        for h in historial:
            try:
                dia = date.fromisoformat(h["fecha"])
                cuando = "hoy" if dia == self.hoy else f"{dia.day} {MESES[dia.month - 1][:3]}"
            except (KeyError, ValueError):
                cuando = ""
            s.blit(fuente(12).render(cuando, True, TENUE), (rect.x + 24, y + 3))
            modo = h.get("modo", "ticket")
            etiqueta(s, NOMBRE_CORTO_MODO.get(modo, modo.upper()), rect.x + 78, y, COLOR_MODO.get(modo, CIAN), 10)
            titulo = cortar(h.get("titulo", h.get("id", "")), fuente(14), rect.w - 360)
            s.blit(fuente(14).render(titulo, True, TEXTO), (rect.x + 172, y + 1))
            for k in range(3):
                estrella(s, (rect.right - 150 + k * 18, y + 10), 6, AMBAR if k < h.get("estrellas", 0) else LINEA, k < h.get("estrellas", 0))
            img = fuente(13, False, True).render(reloj(h.get("segundos", 0)), True, TENUE)
            s.blit(img, (rect.right - 24 - img.get_width(), y + 2))
            y += 34
