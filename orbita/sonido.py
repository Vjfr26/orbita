import array
import math
import random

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


def _barrido(desde: float, hasta: float, duracion: float, volumen: float, onda: str = "cuadrada") -> array.array:
    """Un tono que sube o baja de frecuencia, como los láseres de las consolas antiguas."""
    muestras = array.array("h")
    total = int(FRECUENCIA * duracion)
    fase = 0.0
    for i in range(total):
        avance = i / total
        frecuencia = desde * (hasta / desde) ** avance
        fase += 2 * math.pi * frecuencia / FRECUENCIA
        valor = (1.0 if math.sin(fase) >= 0 else -1.0) * 0.6 if onda == "cuadrada" else math.sin(fase)
        caida = (1 - avance) ** 1.3
        muestras.append(int(32767 * volumen * valor * caida))
    return muestras


def _ruido(duracion: float, volumen: float, grave: float = 0.0, semilla: int = 3) -> array.array:
    """Ruido que se apaga: explosiones y golpes. grave (0–1) lo suaviza para que suene más sordo."""
    azar = random.Random(semilla)
    muestras = array.array("h")
    total = int(FRECUENCIA * duracion)
    anterior = 0.0
    for i in range(total):
        valor = azar.uniform(-1, 1)
        anterior = anterior * grave + valor * (1 - grave)
        caida = (1 - i / total) ** 2.2
        muestras.append(int(32767 * volumen * anterior * caida * (1 + grave * 2)))
    return muestras


def _mezcla(a: array.array, b: array.array) -> array.array:
    """Dos sonidos a la vez, sin pasarse del tope."""
    largo = max(len(a), len(b))
    return array.array("h", (max(-32767, min(32767, (a[i] if i < len(a) else 0) + (b[i] if i < len(b) else 0))) for i in range(largo)))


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
                "blip": ([(1180, 0.018)], 0.08, "cuadrada"),
                "victoria": ([(392, 0.09), (523, 0.09), (659, 0.09), (784, 0.09), (659, 0.09), (1047, 0.35)], 0.3, "cuadrada"),
            }
            frecuencia, _, canales = pygame.mixer.get_init()
            escala = FRECUENCIA / frecuencia
            hechos = {nombre: _tono([(f * escala, d) for f, d in notas], volumen, onda) for nombre, (notas, volumen, onda) in diseño.items()}
            hechos["disparo"] = _barrido(1800 * escala, 300 * escala, 0.16, 0.16)
            hechos["carga"] = _barrido(200 * escala, 900 * escala, 0.35, 0.1, "seno")
            hechos["explosion"] = _ruido(0.45, 0.4, 0.55)
            hechos["golpe"] = _ruido(0.2, 0.45, 0.85, semilla=9)
            hechos["alarma"] = _barrido(440 * escala, 880 * escala, 0.25, 0.14) + _barrido(440 * escala, 880 * escala, 0.25, 0.14)
            hechos["aparece"] = _barrido(90 * escala, 220 * escala, 0.3, 0.2)
            hechos["salto"] = _barrido(180 * escala, 620 * escala, 0.22, 0.14)
            hechos["metal"] = _barrido(2400 * escala, 1600 * escala, 0.08, 0.12) + _ruido(0.12, 0.25, 0.2, semilla=5)
            hechos["rayo"] = _barrido(900 * escala, 120 * escala, 0.4, 0.13, "seno") + _ruido(0.1, 0.15, 0.5, semilla=11)
            hechos["cohete"] = _ruido(0.35, 0.3, 0.92, semilla=13)
            hechos["combo"] = _tono([(n * escala, 0.07) for n in (784, 988, 1175, 1568)], 0.26, "cuadrada")
            hechos["rugido"] = _mezcla(_barrido(160 * escala, 55 * escala, 0.7, 0.22), _ruido(0.7, 0.28, 0.93, semilla=17))
            hechos["fase"] = _barrido(220 * escala, 660 * escala, 0.18, 0.16) * 3
            hechos["jefe_cae"] = _mezcla(_ruido(1.4, 0.5, 0.75, semilla=21), _barrido(300 * escala, 40 * escala, 1.4, 0.2, "seno"))
            for nombre, muestras in hechos.items():
                if canales > 1:
                    muestras = array.array("h", (m for m in muestras for _ in range(canales)))
                self._sonidos[nombre] = pygame.mixer.Sound(buffer=muestras.tobytes())
            self.activo = True
        except Exception:
            self.activo = False

    def sonar(self, nombre: str) -> None:
        if self.activo and nombre in self._sonidos:
            self._sonidos[nombre].play()
