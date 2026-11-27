import array
import math

FRECUENCIA = 44100


def _tono(notas: list[tuple[float, float]], volumen: float = 0.35, onda: str = "seno") -> array.array:
    muestras = array.array("h")
    for frecuencia, duracion in notas:
        total = int(FRECUENCIA * duracion)
        for i in range(total):
            t = i / FRECUENCIA
            fase = 2 * math.pi * frecuencia * t
            valor = math.sin(fase) if onda == "seno" else (1.0 if math.sin(fase) >= 0 else -1.0) * 0.5
            valor += 0.25 * math.sin(2 * fase)
            ataque = min(1.0, i / (FRECUENCIA * 0.006))
            caida = (1 - i / total) ** 1.6
            muestras.append(int(32767 * volumen * valor * ataque * caida / 1.25))
    return muestras


class Sonidos:
    def __init__(self) -> None:
        self.activo = False
        self._sonidos = {}
        try:
            import pygame

            if not pygame.mixer.get_init():
                pygame.mixer.init(FRECUENCIA, -16, 1, 512)
            diseño = {
                "prueba": ([(1320, 0.06)], 0.18, "seno"),
                "fallo": ([(196, 0.12), (165, 0.16)], 0.28, "cuadrada"),
                "guardado": ([(880, 0.04)], 0.12, "seno"),
                "reparado": ([(523, 0.1), (659, 0.1), (784, 0.1), (1047, 0.28)], 0.32, "seno"),
                "estrella": ([(1568, 0.07), (2093, 0.16)], 0.25, "seno"),
                "rango": ([(392, 0.12), (523, 0.12), (659, 0.12), (784, 0.12), (1047, 0.4)], 0.34, "seno"),
                "clic": ([(660, 0.025)], 0.12, "seno"),
            }
            frecuencia, _, canales = pygame.mixer.get_init()
            for nombre, (notas, volumen, onda) in diseño.items():
                muestras = _tono([(f * FRECUENCIA / frecuencia, d) for f, d in notas], volumen, onda)
                if canales > 1:
                    muestras = array.array("h", (m for m in muestras for _ in range(canales)))
                self._sonidos[nombre] = pygame.mixer.Sound(buffer=muestras.tobytes())
            self.activo = True
        except Exception:
            self.activo = False

    def sonar(self, nombre: str) -> None:
        if self.activo and nombre in self._sonidos:
            self._sonidos[nombre].play()
