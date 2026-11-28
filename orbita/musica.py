"""La música: tres temas de chiptune hechos aquí mismo, nota a nota, sin archivos de audio.

Cada tema es un bucle de ocho compases con cuatro voces, como las consolas de 8 bits: melodía
(cuadrada), arpegio (cuadrada fina), bajo (triangular) y batería (ruido). Se generan en un hilo
aparte al arrancar, para no frenar el primer cuadro, y suenan por un canal reservado.
"""
import array
import math
import operator
import random
import threading

FRECUENCIA = 22050   # a media frecuencia: el chiptune no necesita más, y se genera en la mitad de tiempo

NOTAS = {"c": 0, "c#": 1, "d": 2, "d#": 3, "e": 4, "f": 5, "f#": 6, "g": 7, "g#": 8, "a": 9, "a#": 10, "b": 11}
ACORDES = {"m": (0, 3, 7), "M": (0, 4, 7)}

# Cada compás: el acorde (raíz y tipo) y la melodía en corcheas ("-" alarga la anterior, "." es silencio)
TEMAS = {
    "estacion": {
        "bpm": 92, "bajo": "redondo", "bateria": "suave",
        "compases": [
            ("a2", "m", "e5 - a4 c5 e5 - d5 c5"),
            ("f2", "M", "a4 - - c5 f5 - e5 c5"),
            ("c3", "M", "g4 - c5 e5 g5 - e5 c5"),
            ("g2", "M", "d5 - - b4 g4 - . ."),
            ("a2", "m", "e5 - a5 - g5 e5 d5 c5"),
            ("f2", "M", "a4 - c5 a4 f5 - e5 d5"),
            ("g2", "M", "d5 - g5 - f5 d5 b4 g4"),
            ("e2", "M", "g#4 - b4 - e5 - . ."),
        ],
    },
    "combate": {
        "bpm": 138, "bajo": "corcheas", "bateria": "rock",
        "compases": [
            ("e2", "m", "e5 - g5 - b5 a5 g5 f#5"),
            ("c2", "M", "e5 - - - g5 - e5 -"),
            ("d2", "M", "f#5 - a5 - d5 - f#5 a5"),
            ("b1", "M", "b5 - a5 g5 f#5 - d#5 -"),
            ("e2", "m", "e5 g5 b5 g5 e5 - b4 -"),
            ("c2", "M", "c5 e5 g5 e5 c6 - b5 -"),
            ("d2", "M", "a5 - f#5 - d5 - f#5 a5"),
            ("b1", "M", "b5 - - - d#5 - f#5 -"),
        ],
    },
    "jefe": {
        "bpm": 152, "bajo": "galope", "bateria": "fuerte",
        "compases": [
            ("d2", "m", "d5 - - a4 d5 f5 e5 d5"),
            ("a#1", "M", "f5 - - d5 a#4 - d5 -"),
            ("c2", "M", "e5 - - c5 g5 - e5 c5"),
            ("a1", "M", "c#5 - e5 - a5 - g5 e5"),
            ("d2", "m", "d6 - a5 - f5 - d5 -"),
            ("a#1", "M", "a#5 - f5 - d5 - a#4 -"),
            ("c2", "M", "c6 - g5 - e5 - c5 e5"),
            ("a1", "M", "a5 - - - c#6 - e5 -"),
        ],
    },
}


def midi(nota: str) -> int:
    nombre, octava = nota[:-1], int(nota[-1])
    return 12 * (octava + 1) + NOTAS[nombre]


def _hz(n: int) -> float:
    return 440.0 * 2 ** ((n - 69) / 12)


def _tabla(frecuencia: float, forma: str, sr: int) -> list[float]:
    """Unos cuantos periodos de la onda, con la fase exacta: repetida, apenas desafina (menos de 5 cents)."""
    periodo = sr / frecuencia
    veces = max(1, round(240 / periodo))
    largo = max(2, round(veces * periodo))
    tabla = []
    for i in range(largo):
        fase = (i * veces / largo) % 1.0
        if forma == "triangulo":
            tabla.append(4 * fase - 1 if fase < 0.5 else 3 - 4 * fase)
        else:
            tabla.append(1.0 if fase < (0.125 if forma == "fina" else 0.25 if forma == "cuadrada" else 0.5) else -1.0)
    return tabla


class _Pista:
    def __init__(self, largo: int) -> None:
        self.muestras = array.array("f", bytes(4 * largo))

    def nota(self, inicio: int, largo: int, frecuencia: float, forma: str, volumen: float, sr: int,
             caida: float = 1.0, ataque: float = 0.004) -> None:
        if largo <= 0:
            return
        tabla = _tabla(frecuencia, forma, sr)
        onda = (tabla * (largo // len(tabla) + 1))[:largo]
        # La envolvente por tramos de 128 muestras: suena igual y cuesta mucho menos que muestra a muestra
        tramo = 128
        sube = max(1, int(ataque * sr))
        salida = []
        for a in range(0, largo, tramo):
            avance = a / largo
            g = volumen * min(1.0, (a + 1) / sube) * (1 - avance) ** caida if caida else volumen * min(1.0, (a + 1) / sube)
            salida.extend(v * g for v in onda[a:a + tramo])
        self.sumar(inicio, salida)

    def sumar(self, inicio: int, sonido) -> None:
        """Suma el sonido a partir de inicio; lo que se pasa del final entra por el principio, como en un bucle."""
        total = len(self.muestras)
        while len(sonido) and total:
            inicio %= total
            fin = min(total, inicio + len(sonido))
            trozo = sonido[:fin - inicio]
            self.muestras[inicio:fin] = array.array("f", map(operator.add, self.muestras[inicio:fin], trozo))
            sonido = sonido[fin - inicio:]
            inicio = fin


def _golpes(sr: int) -> dict[str, list[float]]:
    azar = random.Random(5)
    # El bombo: un seno que cae de 155 a 45 Hz
    bombo = [math.sin(2 * math.pi * (45 * (i / sr) + 110 / 35 * (1 - math.exp(-35 * i / sr)))) * (1 - i / (0.16 * sr)) ** 2
             for i in range(int(0.16 * sr))]
    caja, anterior = [], 0.0
    for i in range(int(0.14 * sr)):
        anterior = anterior * 0.35 + azar.uniform(-1, 1) * 0.65
        caja.append((anterior * 0.8 + 0.3 * math.sin(2 * math.pi * 190 * i / sr)) * (1 - i / (0.14 * sr)) ** 2.4)
    platillo = [azar.uniform(-1, 1) * (1 - i / (0.035 * sr)) ** 3 for i in range(int(0.035 * sr))]
    return {"bombo": bombo, "caja": caja, "platillo": platillo}


def componer(nombre: str, sr: int = FRECUENCIA) -> array.array:
    """El tema entero en muestras de 16 bits, listo para repetirse sin corte."""
    tema = TEMAS[nombre]
    paso = sr * 60 / tema["bpm"] / 4   # una semicorchea
    compases = tema["compases"]
    largo = round(len(compases) * 16 * paso)
    pistas = {v: _Pista(largo) for v in ("melodia", "arpegio", "bajo", "bateria")}
    golpes = _golpes(sr)

    def en(semicorchea: float) -> int:
        return round(semicorchea * paso)

    for c, (raiz, tipo, melodia) in enumerate(compases):
        base = c * 16
        fondo = midi(raiz)
        acorde = [fondo + 24 + k for k in ACORDES[tipo]] + [fondo + 36]
        # Melodía: corcheas, con lo que se alarga sumado a la nota
        fichas = melodia.split()
        for i, ficha in enumerate(fichas):
            if ficha in ("-", "."):
                continue
            dura = 1
            while i + dura < len(fichas) and fichas[i + dura] == "-":
                dura += 1
            pistas["melodia"].nota(en(base + i * 2), en(dura * 2) - 40, _hz(midi(ficha)), "cuadrada", 0.16, sr, caida=0.5)
        # Arpegio: las notas del acorde en semicorcheas, flojito
        for k in range(16):
            n = acorde[k % len(acorde)] if nombre != "estacion" else acorde[(0, 1, 2, 3, 2, 1)[k % 6]]
            pistas["arpegio"].nota(en(base + k), en(1), _hz(n), "fina", 0.05 if nombre == "estacion" else 0.045, sr, caida=1.4)
        # Bajo
        estilo = tema["bajo"]
        if estilo == "redondo":
            for k, dura in ((0, 6), (6, 2), (8, 8)):
                n = fondo + 12 if k == 6 else fondo
                pistas["bajo"].nota(en(base + k), en(dura) - 30, _hz(n), "triangulo", 0.34, sr, caida=0.6)
        elif estilo == "corcheas":
            for k in range(0, 16, 2):
                n = fondo + (12 if k in (6, 14) else 0)
                pistas["bajo"].nota(en(base + k), en(2) - 60, _hz(n), "triangulo", 0.36, sr, caida=0.4)
        else:   # galope: semicorcheas que suben y bajan de octava
            for k in range(16):
                n = fondo + (12 if k % 2 else 0) + (7 if k in (12, 13) else 0)
                pistas["bajo"].nota(en(base + k), en(1) - 20, _hz(n), "triangulo", 0.34, sr, caida=0.3)
        # Batería
        estilo = tema["bateria"]
        for k in range(16):
            momento = en(base + k)
            if estilo == "suave":
                if k == 0:
                    pistas["bateria"].sumar(momento, [v * 0.35 for v in golpes["bombo"]])
                if k % 4 == 2:
                    pistas["bateria"].sumar(momento, [v * 0.08 for v in golpes["platillo"]])
                continue
            if k % 4 == 0 and (estilo == "fuerte" or k in (0, 8)):
                pistas["bateria"].sumar(momento, [v * 0.5 for v in golpes["bombo"]])
            if k in (4, 12):
                pistas["bateria"].sumar(momento, [v * 0.3 for v in golpes["caja"]])
            if k % 2 == 0 or estilo == "fuerte":
                pistas["bateria"].sumar(momento, [v * (0.1 if k % 4 == 2 else 0.06) for v in golpes["platillo"]])
        if c == len(compases) - 1 and estilo != "suave":   # el redoble del final, que empalma con la vuelta
            for k in (13, 14, 15):
                pistas["bateria"].sumar(en(base + k), [v * 0.26 for v in golpes["caja"]])
    mezcla = pistas["melodia"].muestras
    for nombre_pista in ("arpegio", "bajo", "bateria"):
        mezcla = array.array("f", map(operator.add, mezcla, pistas[nombre_pista].muestras))
    pico = max(1e-6, max(map(abs, mezcla)))
    escala = 32767 * min(1.0, 0.92 / pico)
    return array.array("h", (int(v * escala) for v in mezcla))


class Musica:
    """Pone el tema que toca, con un fundido al cambiar, y se calla con M."""

    VOLUMEN = 0.42

    def __init__(self, activa: bool = True, generar: bool = True) -> None:
        self.activa = activa
        self.listos: dict[str, object] = {}
        self.sonando: str | None = None
        self.deseado: str | None = None
        self.canales: list = []
        self._cerrojo = threading.Lock()
        try:
            import pygame

            if not pygame.mixer.get_init():
                return
            pygame.mixer.set_reserved(2)   # dos, para fundir un tema con el siguiente
            self.canales = [pygame.mixer.Channel(0), pygame.mixer.Channel(1)]
        except Exception:
            self.canales = []
            return
        if generar:
            threading.Thread(target=self._generar, daemon=True, name="musica").start()

    def _generar(self) -> None:
        import pygame

        try:
            frecuencia, _, canales = pygame.mixer.get_init()
        except Exception:
            return
        for nombre in ("estacion", "combate", "jefe"):
            muestras = componer(nombre)
            repetir = max(1, round(frecuencia / FRECUENCIA))   # a la frecuencia del mezclador, repitiendo cada muestra
            veces = repetir * canales
            if veces > 1:
                muestras = array.array("h", (m for m in muestras for _ in range(veces)))
            try:
                sonido = pygame.mixer.Sound(buffer=muestras.tobytes())
            except Exception:
                return
            with self._cerrojo:
                self.listos[nombre] = sonido

    def poner(self, tema: str | None) -> None:
        """Lo llama la app cada cuadro con el tema de la pantalla; sólo hace algo cuando cambia o cuando ya está listo."""
        self.deseado = tema
        if not self.canales:
            return
        objetivo = tema if self.activa else None
        if objetivo == self.sonando:
            return
        with self._cerrojo:
            sonido = self.listos.get(objetivo) if objetivo else None
        if objetivo and sonido is None:
            return   # todavía generándose: entra en cuanto esté
        viejo, nuevo = self.canales
        if self.sonando:
            viejo.fadeout(500)
        self.sonando = objetivo
        if sonido is not None:
            nuevo.set_volume(self.VOLUMEN)
            nuevo.play(sonido, loops=-1, fade_ms=700)
            self.canales = [nuevo, viejo]

    def alternar(self) -> bool:
        self.activa = not self.activa
        self.poner(self.deseado)
        return self.activa
