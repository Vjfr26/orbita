import os
from pathlib import Path

import pygame

from ..contenido import ACADEMIA, Sector, Ticket, cargar_academia, cargar_sectores
from ..musica import Musica
from ..progreso import Progreso
from ..sonido import Sonidos
from .efectos import Avisos, Cielo, Particulas, Toasts
from . import pixel as px
from .estacion import Estacion
from .tema import ALTO, ANCHO, FONDO, fuente, parrafo

RECURSOS = Path(__file__).parent.parent / "recursos"


class App:
    def __init__(self, sectores: list[Sector] | None = None, progreso: Progreso | None = None) -> None:
        pygame.mixer.pre_init(44100, -16, 1, 512)
        pygame.init()
        fuente.cache_clear()
        parrafo.cache_clear()
        px.letra.cache_clear()
        px.retrato.cache_clear()
        pygame.display.set_caption("Órbita")
        try:
            self.pantalla = pygame.display.set_mode((ANCHO, ALTO), pygame.SCALED | pygame.RESIZABLE)
        except pygame.error:
            self.pantalla = pygame.display.set_mode((ANCHO, ALTO))
        try:
            pygame.display.set_icon(pygame.image.load(RECURSOS / "orbita.png"))
        except (pygame.error, FileNotFoundError):
            pass
        try:
            luna = pygame.image.load(RECURSOS / "luna.png")
            self.avatar_luna = pygame.transform.smoothscale(luna.convert_alpha(), (52, 52))
        except (pygame.error, FileNotFoundError):
            self.avatar_luna = None
        self.reloj = pygame.time.Clock()
        pygame.key.set_repeat(380, 32)
        pygame.key.start_text_input()
        self.sectores = sectores or cargar_sectores()
        self.academia = cargar_academia()
        self.progreso = progreso or Progreso.cargar()
        self.sonidos = Sonidos()
        # Con el audio de mentira (las pruebas) no se compone: no se oiría
        self.musica = Musica(self.progreso.ajustes.get("musica", True), generar=os.environ.get("SDL_AUDIODRIVER") != "dummy")
        self.cielo, self.particulas, self.avisos, self.toasts = Cielo(), Particulas(), Avisos(), Toasts()
        self.xp_mostrada = float(self.progreso.xp)
        self.escena = Estacion(self)
        self.seguir = True

    def ir(self, escena) -> None:
        self.escena.salir()
        self.escena = escena

    def ir_a_estacion(self) -> None:
        estacion = Estacion(self)
        sector = getattr(self.escena, "sector", None)
        if sector is self.academia:
            estacion.sector = ACADEMIA
        elif isinstance(sector, Sector) and sector in self.sectores:
            estacion.sector = self.sectores.index(sector)
        self.ir(estacion)

    def sector_de(self, ticket: Ticket) -> Sector:
        if ticket.sector == ACADEMIA:
            return self.academia
        return next(s for s in self.sectores if ticket in s.tickets)

    def siguiente_de(self, ticket: Ticket) -> Ticket | None:
        sector = self.sector_de(ticket)
        i = sector.tickets.index(ticket)
        return sector.tickets[i + 1] if i + 1 < len(sector.tickets) else None

    def abrir_ticket(self, ticket: Ticket) -> None:
        from .sala import Sala

        if ticket.sector == ACADEMIA:
            from .aula import Aula

            self.ir(Aula(self, ticket, self.academia, self.academia.lecciones[ticket.id]))
            return
        self.ir(Sala(self, ticket, self.sector_de(ticket)))

    def abrir_sesion(self, sesion) -> None:
        from .sala import Sala

        self.progreso.guardar_sesion(sesion)
        self.ir(Sala(self, sesion.ticket, None, sesion))

    def ir_a_practica(self) -> None:
        from .practica import PantallaPractica

        self.ir(PantallaPractica(self))

    def paso(self, dt: float, eventos: list[pygame.event.Event]) -> None:
        for e in eventos:
            if e.type == pygame.QUIT:
                self.seguir = False
            elif self._tecla_musica(e):
                self.alternar_musica()
            else:
                self.escena.evento(e)
        self.escena.actualizar(dt)
        self.musica.poner(getattr(self.escena, "tema_musica", "estacion"))
        self.xp_mostrada += (self.progreso.xp - self.xp_mostrada) * min(1.0, dt * 3)
        self.pantalla.fill(FONDO)
        self.cielo.dibujar(self.pantalla, dt)
        self.escena.dibujar(self.pantalla, dt)
        self.particulas.dibujar(self.pantalla, dt)
        self.avisos.dibujar(self.pantalla, dt)
        self.toasts.dibujar(self.pantalla, dt)
        pygame.display.flip()

    def _tecla_musica(self, e: pygame.event.Event) -> bool:
        """M quita o pone la música; en una sala, donde se escribe código, Ctrl+M."""
        if e.type != pygame.KEYDOWN or e.key != pygame.K_m:
            return False
        return bool(e.mod & pygame.KMOD_CTRL) or not getattr(self.escena, "escribe", False)

    def alternar_musica(self) -> None:
        activa = self.musica.alternar()
        self.progreso.ajustes["musica"] = activa
        self.progreso.guardar()
        self.toasts.mostrar("Música", "Suena otra vez" if activa else "En silencio", px.AGUA if activa else px.GRIS)

    def correr(self) -> None:
        while self.seguir:
            dt = self.reloj.tick(60) / 1000
            self.paso(min(dt, 0.1), pygame.event.get())
        self.escena.salir()
        pygame.quit()
