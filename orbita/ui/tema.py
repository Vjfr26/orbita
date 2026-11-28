from functools import cache

import pygame

ANCHO, ALTO = 1280, 800

FONDO = (7, 11, 20)
SUPERFICIE = (14, 21, 36)
ELEVADA = (20, 29, 48)
LINEA = (30, 43, 69)
TEXTO = (232, 238, 251)
TENUE = (139, 156, 184)
CIAN = (79, 214, 255)
AZUL = (91, 157, 251)
MORADO = (157, 123, 255)
VERDE = (52, 217, 154)
AMBAR = (255, 180, 84)
ROJO = (255, 107, 107)

COLOR_TIPO = {"bug": ROJO, "tarea": AZUL, "pruebas": MORADO, "mejora": VERDE, "rendimiento": AMBAR}
NOMBRE_TIPO = {"bug": "BUG", "tarea": "TAREA", "pruebas": "PRUEBAS", "mejora": "MEJORA", "rendimiento": "RENDIMIENTO"}


@cache
def fuente(tamano: int, negrita: bool = False, mono: bool = False) -> pygame.font.Font:
    nombres = "jetbrainsmono,dejavusansmono,ubuntumono,notosansmono,monospace" if mono else "inter,ubuntu,notosans,dejavusans,sans"
    return pygame.font.SysFont(nombres, tamano, bold=negrita)


def mezclar(a: tuple, b: tuple, t: float) -> tuple:
    return tuple(int(x + (y - x) * max(0.0, min(1.0, t))) for x, y in zip(a, b))


def suave(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 3


def rebote(t: float) -> float:
    t = max(0.0, min(1.0, t))
    c = 1.70158
    return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2


def partir(texto: str, tipo: pygame.font.Font, ancho: int) -> list[str]:
    lineas: list[str] = []
    for bloque in texto.split("\n"):
        actual = ""
        for palabra in bloque.split(" "):
            prueba = f"{actual} {palabra}".strip()
            if tipo.size(prueba)[0] <= ancho or not actual:
                actual = prueba
            else:
                lineas.append(actual)
                actual = palabra
        lineas.append(actual)
    return lineas


@cache
def parrafo(texto: str, tamano: int, ancho: int, color: tuple, color_codigo: tuple, alto_linea: int,
            familia: str = "sistema") -> pygame.Surface:
    """Texto partido en líneas; lo que va entre `comillas invertidas` sale como código."""
    if familia == "pixel":
        from .pixel import letra

        normal, mono = letra(tamano), fuente(tamano - 3, False, True)
    else:
        normal, mono = fuente(tamano), fuente(tamano - 1, False, True)
    hueco = normal.size(" ")[0]
    lineas: list[list[tuple[str, bool, int]]] = [[]]
    x = 0
    for n, bloque in enumerate(texto.split("\n")):
        if n:
            lineas.append([])
            x = 0
        anterior = " "
        for i, trozo in enumerate(bloque.split("`")):
            es_codigo = i % 2 == 1
            pegado = not anterior[-1:].isspace() and not trozo[:1].isspace()
            for k, palabra in enumerate(trozo.split(" ")):
                if not palabra:
                    continue
                tipo = mono if es_codigo else normal
                w = tipo.size(palabra)[0]
                separacion = 0 if (k == 0 and pegado) or not lineas[-1] else hueco
                if x + separacion + w > ancho and lineas[-1]:
                    lineas.append([])
                    x, separacion = 0, 0
                lineas[-1].append((palabra, es_codigo, x + separacion))
                x += separacion + w
            anterior = trozo or anterior
    capa = pygame.Surface((ancho, max(1, len(lineas)) * alto_linea), pygame.SRCALPHA)
    for fila, linea in enumerate(lineas):
        for palabra, es_codigo, px in linea:
            tipo = mono if es_codigo else normal
            capa.blit(tipo.render(palabra, familia != "pixel" or es_codigo, color_codigo if es_codigo else color),
                      (px, fila * alto_linea + (1 if es_codigo else 0) + (2 if es_codigo and familia == "pixel" else 0)))
    return capa


def caja(superficie: pygame.Surface, rect: pygame.Rect, color=SUPERFICIE, borde=LINEA, radio: int = 14, grosor: int = 1) -> None:
    pygame.draw.rect(superficie, color, rect, border_radius=radio)
    if borde:
        pygame.draw.rect(superficie, borde, rect, grosor, border_radius=radio)


@cache
def _halo(radio: int, color: tuple, alfa: int) -> pygame.Surface:
    capa = pygame.Surface((radio * 2, radio * 2), pygame.SRCALPHA)
    for r in range(radio, 0, -2):
        pygame.draw.circle(capa, (*color, int(alfa * (1 - r / radio) ** 1.8)), (radio, radio), r)
    return capa


def brillo(superficie: pygame.Surface, centro: tuple[int, int], radio: int, color: tuple, intensidad: float = 1.0) -> None:
    alfa = int(max(0.0, min(1.0, intensidad)) * 110) // 10 * 10
    if alfa:
        superficie.blit(_halo(int(radio), tuple(color), alfa), (int(centro[0] - radio), int(centro[1] - radio)))


def llama(superficie: pygame.Surface, x: int, y: int, alto: int, viva: bool, t: float = 0.0) -> None:
    import math

    def gota(escala: float, color: tuple) -> None:
        puntos = []
        for i in range(40):
            a = i / 40 * math.tau
            vaiven = math.sin(t * 8 + i) * 0.04 if viva else 0
            px = math.sin(a) * math.sin(a / 2) ** 1.4 * 0.62 + vaiven * (1 - math.cos(a)) / 2
            py = -math.cos(a)
            puntos.append((x + px * alto * escala, y - alto * escala + py * alto * escala))
        pygame.draw.polygon(superficie, color, puntos)

    gota(0.5, (255, 120, 50) if viva else (70, 84, 108))
    if viva:
        gota(0.3, (255, 214, 102))


def ajustar(texto: str, tipo: pygame.font.Font, ancho: int) -> str:
    if tipo.size(texto)[0] <= ancho:
        return texto
    while texto and tipo.size("…" + texto)[0] > ancho:
        texto = texto[1:]
    return "…" + texto


def cortar(texto: str, tipo: pygame.font.Font, ancho: int) -> str:
    if tipo.size(texto)[0] <= ancho:
        return texto
    while texto and tipo.size(texto.rstrip() + "…")[0] > ancho:
        texto = texto[:-1]
    return texto.rstrip() + "…"


def estrella(superficie: pygame.Surface, centro: tuple[float, float], radio: float, color: tuple, rellena: bool = True) -> None:
    import math

    puntos = []
    for i in range(10):
        r = radio if i % 2 == 0 else radio * 0.45
        angulo = -math.pi / 2 + i * math.pi / 5
        puntos.append((centro[0] + r * math.cos(angulo), centro[1] + r * math.sin(angulo)))
    if rellena:
        pygame.draw.polygon(superficie, color, puntos)
    else:
        pygame.draw.polygon(superficie, color, puntos, 2)
