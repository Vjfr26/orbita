import math
import random

import pygame

from .tema import ALTO, ANCHO, brillo, fuente


class Cielo:
    """Fondo de estrellas que titilan y se desplazan despacio."""

    def __init__(self, cantidad: int = 170, semilla: int = 7) -> None:
        azar = random.Random(semilla)
        self.estrellas = [
            (azar.uniform(0, ANCHO), azar.uniform(0, ALTO), azar.uniform(0.3, 1.0), azar.uniform(0, 6.28), azar.choice((1, 1, 1, 2)))
            for _ in range(cantidad)
        ]
        self.t = 0.0

    def dibujar(self, s: pygame.Surface, dt: float) -> None:
        self.t += dt
        for x, y, prof, fase, tam in self.estrellas:
            px = (x - self.t * 6 * prof) % ANCHO
            luz = 0.55 + 0.45 * math.sin(self.t * 1.7 * prof + fase)
            valor = int(70 + 150 * prof * luz)
            pygame.draw.circle(s, (valor, valor, min(255, valor + 30)), (px, y), tam)


class Particulas:
    def __init__(self) -> None:
        self.lista: list[list] = []

    def estallido(self, x: float, y: float, color: tuple, cantidad: int = 40, fuerza: float = 260) -> None:
        for _ in range(cantidad):
            angulo = random.uniform(0, math.tau)
            v = random.uniform(0.25, 1.0) * fuerza
            self.lista.append([x, y, math.cos(angulo) * v, math.sin(angulo) * v, random.uniform(0.5, 1.1), color, random.uniform(2, 4)])

    def dibujar(self, s: pygame.Surface, dt: float) -> None:
        vivas = []
        for p in self.lista:
            p[0] += p[2] * dt
            p[1] += p[3] * dt
            p[3] += 240 * dt
            p[2] *= 0.985
            p[4] -= dt
            if p[4] > 0:
                vivas.append(p)
                alfa = max(0.0, min(1.0, p[4]))
                color = tuple(int(c * alfa) for c in p[5])
                pygame.draw.circle(s, color, (p[0], p[1]), p[6] * (0.5 + alfa / 2))
        self.lista = vivas


class Avisos:
    """Textos que suben y se desvanecen (+50 XP, logros…)."""

    def __init__(self) -> None:
        self.lista: list[list] = []

    def lanzar(self, texto: str, x: float, y: float, color: tuple, tamano: int = 26) -> None:
        self.lista.append([texto, x, y, color, 0.0, tamano])

    def dibujar(self, s: pygame.Surface, dt: float) -> None:
        vivos = []
        for a in self.lista:
            a[4] += dt
            if a[4] < 1.6:
                vivos.append(a)
                imagen = fuente(a[5], True).render(a[0], True, a[3])
                imagen.set_alpha(int(255 * min(1.0, (1.6 - a[4]) / 0.6)))
                s.blit(imagen, imagen.get_rect(center=(a[1], a[2] - a[4] * 40)))
        self.lista = vivos


class Toasts:
    def __init__(self) -> None:
        self.lista: list[list] = []

    def mostrar(self, titulo: str, texto: str, color: tuple) -> None:
        self.lista.append([titulo, texto, color, 0.0])

    def dibujar(self, s: pygame.Surface, dt: float) -> None:
        from . import pixel as px

        y = 190
        vivos = []
        for t in self.lista:
            t[3] += dt
            if t[3] > 4.2:
                continue
            vivos.append(t)
            entrada = min(1.0, t[3] / 0.3)
            salida = min(1.0, (4.2 - t[3]) / 0.4)
            x = ANCHO - 20 - 310 * entrada * salida
            rect = pygame.Rect(int(x), y, 290, 58)
            px.marco(s, rect, (18, 20, 36), t[2], px.mezclar(t[2], px.BLANCO, 0.4))
            px.texto_con_sombra(s, t[0].upper(), px.letra(16, "titulo"), t[2], (rect.x + 14, rect.y + 8))
            s.blit(px.letra(22).render(t[1], False, px.BLANCO), (rect.x + 14, rect.y + 28))
            y += 70
        self.lista = vivos
