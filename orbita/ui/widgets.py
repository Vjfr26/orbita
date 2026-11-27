from functools import cache

import pygame

from .tema import CIAN, ELEVADA, FONDO, LINEA, MORADO, ROJO, TENUE, TEXTO, fuente, mezclar


@cache
def degradado(ancho: int, alto: int, radio: int, a: tuple = CIAN, b: tuple = MORADO) -> pygame.Surface:
    capa = pygame.Surface((ancho, alto), pygame.SRCALPHA)
    for x in range(ancho):
        pygame.draw.line(capa, (*mezclar(a, b, x / max(1, ancho - 1)), 255), (x, 0), (x, alto))
    mascara = pygame.Surface((ancho, alto), pygame.SRCALPHA)
    pygame.draw.rect(mascara, (255, 255, 255, 255), mascara.get_rect(), border_radius=radio)
    capa.blit(mascara, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
    return capa


class Boton:
    def __init__(self, texto: str, rect: pygame.Rect, accion, estilo: str = "secundario", tamano: int = 16) -> None:
        self.texto, self.rect, self.accion, self.estilo, self.tamano = texto, rect, accion, estilo, tamano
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
        if self.estilo == "primario":
            s.blit(degradado(r.w, r.h, 10), r.topleft)
            if self.encima and self.activo:
                pygame.draw.rect(s, (255, 255, 255), r, 2, border_radius=10)
            color = FONDO
        else:
            fondo = mezclar(ELEVADA, LINEA, 0.6) if self.encima and self.activo else ELEVADA
            pygame.draw.rect(s, fondo, r, border_radius=10)
            borde = ROJO if self.estilo == "peligro" else (CIAN if self.encima and self.activo else LINEA)
            pygame.draw.rect(s, borde, r, 1, border_radius=10)
            color = ROJO if self.estilo == "peligro" else TEXTO
        if not self.activo:
            color = TENUE
        imagen = fuente(self.tamano, True).render(self.texto, True, color)
        s.blit(imagen, imagen.get_rect(center=r.center))


def etiqueta(s: pygame.Surface, texto: str, x: int, y: int, color: tuple, tamano: int = 12) -> pygame.Rect:
    imagen = fuente(tamano, True).render(texto, True, color)
    rect = pygame.Rect(x, y, imagen.get_width() + 16, imagen.get_height() + 6)
    capa = pygame.Surface(rect.size, pygame.SRCALPHA)
    pygame.draw.rect(capa, (*color, 38), capa.get_rect(), border_radius=rect.h // 2)
    pygame.draw.rect(capa, (*color, 150), capa.get_rect(), 1, border_radius=rect.h // 2)
    s.blit(capa, rect.topleft)
    s.blit(imagen, (x + 8, y + 3))
    return rect
