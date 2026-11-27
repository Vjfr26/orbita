"""Dibuja el icono de Órbita: python empaquetar/icono.py RUTA.png [TAMAÑO]"""
import math
import os
import sys

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame  # noqa: E402

FONDO, ANILLO, LUZ, NUCLEO = (10, 16, 30), (79, 214, 255), (157, 123, 255), (232, 238, 251)


def dibujar(tamano: int) -> pygame.Surface:
    grande = tamano * 4
    s = pygame.Surface((grande, grande), pygame.SRCALPHA)
    pygame.draw.rect(s, FONDO, s.get_rect(), border_radius=grande // 5)
    c = grande // 2
    halo = pygame.Surface((grande, grande), pygame.SRCALPHA)
    for r in range(grande // 3, 0, -grande // 60):
        capa_halo = pygame.Surface((grande, grande), pygame.SRCALPHA)
        pygame.draw.circle(capa_halo, (*ANILLO, 10), (c, c), r)
        halo.blit(capa_halo, (0, 0))
    s.blit(halo, (0, 0))
    orbita = pygame.Rect(0, 0, int(grande * 0.78), int(grande * 0.34))
    orbita.center = (c, c)
    capa = pygame.Surface((grande, grande), pygame.SRCALPHA)
    pygame.draw.ellipse(capa, ANILLO, orbita, grande // 36)
    girada = pygame.transform.rotate(capa, 24)
    s.blit(girada, girada.get_rect(center=(c, c)))
    pygame.draw.circle(s, NUCLEO, (c, c), grande // 8)
    pygame.draw.circle(s, LUZ, (c, c), grande // 8, grande // 40)
    angulo = math.radians(-24 - 35)
    sx = c + math.cos(angulo) * orbita.w / 2 * 0.98
    sy = c + math.sin(angulo) * orbita.w / 2 * 0.43
    pygame.draw.circle(s, LUZ, (int(sx), int(sy)), grande // 22)
    pygame.draw.circle(s, NUCLEO, (int(sx), int(sy)), grande // 22, grande // 90)
    return pygame.transform.smoothscale(s, (tamano, tamano))


if __name__ == "__main__":
    pygame.init()
    tamano = int(sys.argv[2]) if len(sys.argv) > 2 else 256
    pygame.image.save(dibujar(tamano), sys.argv[1])
