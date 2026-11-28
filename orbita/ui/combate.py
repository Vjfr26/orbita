"""El combate de una sala: bichos con habilidades, armas del robot, combos y la escena en pixel art.

Las reglas no cambian: un bicho cae cuando su prueba pasa y ataca mientras falla. Lo que cambia con
cada sector es cómo se ven, cómo atacan y cómo caen.
"""
import math
import random
import re
import zlib

import pygame

from .. import pruebas
from ..progreso import ESCUDO
from . import pixel as px
from .perfiles import MEZCLA, Perfil

ROBOT_X = 34
ATAQUES_POR_TURNO = 3
NO_ARRANCA = "el código no arranca"


def nombre_visible(nombre: str) -> str:
    return nombre.removeprefix("mutante: ").removeprefix("test_").replace("_", " ")


class Bicho:
    def __init__(self, nombre: str, oculto: bool, perfil: Perfil) -> None:
        self.nombre = nombre
        self.oculto = oculto
        self.mensaje = ""
        semilla = zlib.crc32(nombre.encode("utf-8"))
        self.habilidad = MEZCLA[semilla % len(MEZCLA)] if perfil.habilidad == "mezcla" else perfil.habilidad
        self.tam = perfil.tam
        self.hp = 2 if self.habilidad == "coraza" else 1
        self.coraza = self.habilidad == "coraza"
        self.crias = [random.uniform(0, math.tau) for _ in range(3)] if self.habilidad == "enjambre" else []
        self.x = px.ANCHO_SALA + 10 + random.uniform(0, 40)
        self.destino = 200.0
        self.base = 200.0
        self.avance = 0.0
        self.fila = 0
        self.estado = "vivo"
        self.fase = random.uniform(0, 6.28)
        self.golpe = 0.0
        self.muerte = 0.0
        self.ataque: dict | None = None
        self.ataques = 0
        self.visto = 0.0
        self.forma = 0

    @property
    def vivo(self) -> bool:
        return self.estado == "vivo"

    @property
    def centro(self) -> float:
        return self.x + self.tam / 2 + 1

    def imagen(self, t: float) -> pygame.Surface:
        rapido = 8 if self.habilidad == "rapido" else 3
        fotograma = int(t * rapido + self.fase) % 2
        img = px.monstruo(self.nombre, fotograma, self.oculto, self.tam, self.coraza and self.hp > 1, self.forma)
        if self.golpe > 0:
            blanco = img.copy()
            blanco.fill((255, 255, 255, 0), special_flags=pygame.BLEND_RGBA_MAX)
            return blanco
        return img


class Combate:
    def __init__(self, perfil: Perfil, arma: tuple[str, str, int, int], sonidos, escudo: int = ESCUDO) -> None:
        self.perfil, self.arma, self.sonidos = perfil, arma, sonidos
        self.suelo = 56 if perfil.escenario == "exterior" else px.SUELO
        self.escudo = escudo
        self.t = 0.0
        self.reiniciar()
        self.banner = 0.0

    def reiniciar(self) -> None:
        self.bichos: list[Bicho] = []
        self.acciones: list[tuple[str, Bicho]] = []
        self.accion: tuple[str, Bicho] | None = None
        self.t_accion = 0.0
        self.disparos: list[dict] = []
        self.chispas: list[list] = []
        self.destellos: list[list] = []
        self.sueltas: list[list] = []
        self.robot_x = -24.0
        self.robot_estado = "andar"
        self.robot_t = 0.0
        self.temblor = 0.0
        self.alerta = 0.0
        self.primera = True
        self.anterior: pruebas.Resultado | None = None
        self.caidos_turno = 0
        self.combo: list | None = None
        self.textos: list[list] = []
        self.fogonazo = 0.0

    # Turnos

    @property
    def ocupado(self) -> bool:
        return bool(self.acciones or self.accion or self.disparos)

    def dano_pendiente(self) -> int:
        return sum(self.perfil.dano for tipo, _ in self.acciones if tipo == "atacar")

    def _nuevo(self, nombre: str, oculto: bool) -> Bicho:
        b = Bicho(nombre, oculto, self.perfil)
        self.bichos.append(b)
        return b

    def llegar(self, r: pruebas.Resultado) -> None:
        """Traduce un resultado de las pruebas en el turno: primero dispara el robot, luego aparecen y atacan."""
        anterior, self.anterior = self.anterior, r
        self.caidos_turno = 0
        por_nombre = {b.nombre: b for b in self.bichos if b.estado != "muerto"}
        pruebas_por_nombre = {p.nombre: p for p in r.pruebas}
        visibles_ok = r.visibles_bien
        if self.primera:
            self.primera = False
            for p in r.pruebas:
                if not p.oculta and not p.bien:
                    self._nuevo(p.nombre, False).mensaje = p.mensaje
                elif p.oculta and not (visibles_ok and p.bien):
                    self._nuevo(p.nombre, True)
            if r.problema and not r.pruebas:
                self._nuevo(NO_ARRANCA, False).mensaje = r.problema
            self.bichos.sort(key=lambda b: b.oculto)
            self._colocar()
            if visibles_ok:
                for b in [b for b in self.bichos if b.oculto]:
                    p = pruebas_por_nombre.get(b.nombre)
                    if p and not p.bien:
                        b.mensaje = p.mensaje
                        self.acciones.append(("revelar", b))
            return
        disparos, apariciones, ataques = [], [], []
        if r.problema:
            for b in por_nombre.values():
                if not b.oculto:
                    b.mensaje = r.problema
                    ataques.append(b)
            if not por_nombre:
                b = self._nuevo(NO_ARRANCA, False)
                b.mensaje = r.problema
                ataques.append(b)
        else:
            for nombre, b in por_nombre.items():
                if nombre == NO_ARRANCA:
                    disparos.append(b)
                    continue
                p = pruebas_por_nombre.get(nombre)
                if p is None or (b.oculto and not visibles_ok):
                    continue
                if p.bien:
                    disparos.append(b)
                    continue
                b.mensaje = p.mensaje
                if b.oculto:
                    apariciones.append(("revelar", b))
                ataques.append(b)
            for p in r.pruebas:
                if not p.bien and p.nombre not in por_nombre and (not p.oculta or visibles_ok):
                    b = self._nuevo(p.nombre, False)
                    b.mensaje = p.mensaje
                    apariciones.append(("aparece", b))
                    ataques.append(b)
            if not visibles_ok and anterior and anterior.visibles_bien:
                for p in r.pruebas:
                    if p.oculta and p.nombre not in por_nombre:
                        self._nuevo(p.nombre, True)
        self.bichos.sort(key=lambda b: b.oculto)
        self._colocar()
        ataques.sort(key=lambda b: b.oculto)
        self.acciones += [("disparar", b) for b in disparos] + apariciones
        self.acciones += [("atacar", b) for b in ataques[:ATAQUES_POR_TURNO]]

    def _colocar(self) -> None:
        delante = [b for b in self.bichos if b.estado != "muerto" and not b.oculto]
        detras = [b for b in self.bichos if b.estado != "muerto" and b.oculto]
        tam = self.perfil.tam
        limite = px.ANCHO_SALA - tam - 4
        hasta_delante = min(limite, 230 if detras else limite)
        desde_detras = max(150, limite - min(len(detras), 6) * (tam // 2 + 6))
        for fila, grupo, desde, hasta in ((0, delante, 100, hasta_delante), (1, detras, desde_detras, limite)):
            n = len(grupo)
            for i, b in enumerate(grupo):
                b.fila = fila
                b.base = desde + (hasta - desde) * ((i + 0.5) / n if n > 1 else 0.6)
                b.destino = max(ROBOT_X + 26, b.base - b.avance)

    # Acciones

    def _empezar(self) -> None:
        self.accion = self.acciones.pop(0)
        self.t_accion = 0.0
        tipo, b = self.accion
        if tipo == "disparar":
            self._disparar(b)
        elif tipo == "atacar":
            self._atacar(b)
        elif tipo in ("revelar", "aparece"):
            b.oculto = False
            b.golpe = 0.25
            b.visto = 1.2
            self.sonidos.sonar("aparece")
            self._colocar()

    def _disparar(self, b: Bicho) -> None:
        _, tipo, dano, cuantos = self.arma
        self.robot_estado, self.robot_t = "disparo", 0.2
        y = self.suelo - (17 if self.perfil.escenario == "exterior" else 6)
        x = ROBOT_X + 19
        sonido = {"rayo": "rayo", "cohete": "cohete", "orbital": "rayo", "plasma": "cohete"}.get(tipo, "disparo")
        self.sonidos.sonar(sonido)
        for i in range(cuantos):
            d = {"tipo": tipo, "x": x, "y": y, "objetivo": b, "dano": dano, "t": 0.0, "retraso": 0.0, "x0": x, "y0": y}
            if tipo == "doble":
                d["y"] = d["y0"] = y + (-2 if i == 0 else 2)
            elif tipo == "rafaga":
                d["retraso"] = i * 0.09
            elif tipo == "cohete":
                d["retraso"] = i * 0.15
                d["y0"] = y - 3
            elif tipo == "orbital":
                d["retraso"] = i * 0.14
                d["x"] = b.centro + (i - 1) * 4
                d["y"] = -10.0
            self.disparos.append(d)

    def _atacar(self, b: Bicho) -> None:
        b.ataques += 1
        habilidad = b.habilidad
        if habilidad == "mutar":
            habilidad = ("escupir", "laser", "coraza")[b.ataques % 3]
        dano = self.perfil.dano
        y = self.suelo - b.tam // 2 - 2
        if habilidad == "enjambre":
            for i in range(3):
                self.disparos.append({"tipo": "cria", "x": b.centro, "y": y + random.uniform(-6, 2), "objetivo": None, "t": 0.0,
                                      "retraso": i * 0.1, "dano": dano if i == 0 else 0, "nombre": b.nombre})
            self.sonidos.sonar("aparece")
        elif habilidad in ("coraza", "invisible"):
            b.ataque = {"tipo": "embestir", "t": 0.0, "dano": dano, "hecho": False}
            b.visto = 1.0
            self.sonidos.sonar("salto")
        elif habilidad == "saltar":
            b.ataque = {"tipo": "saltar", "t": 0.0, "dano": dano, "hecho": False}
            self.sonidos.sonar("salto")
        elif habilidad == "laser":
            b.ataque = {"tipo": "laser", "t": 0.0, "dano": dano, "hecho": False}
            self.sonidos.sonar("carga")
        elif habilidad == "rapido":
            for i in range(2):
                self.disparos.append({"tipo": "baba", "x": b.x, "y": y, "objetivo": None, "t": 0.0, "retraso": i * 0.14,
                                      "dano": (dano + 1) // 2 if i == 0 else dano // 2, "color": px.rampa_de(b.nombre)[1], "v": 340})
            self.sonidos.sonar("aparece")
        else:
            self.disparos.append({"tipo": "baba", "x": b.x, "y": y, "objetivo": None, "t": 0.0, "retraso": 0.0, "dano": dano,
                                  "color": px.rampa_de(b.nombre)[1], "v": 230, "gorda": habilidad == "dividir"})
            self.sonidos.sonar("aparece")
        if b.habilidad == "saltar":
            b.avance = min(b.avance + 16, b.base - ROBOT_X - 26)
            b.destino = max(ROBOT_X + 26, b.base - b.avance)

    def _herir(self, dano: int, color: tuple) -> None:
        if dano <= 0:
            return
        self.escudo = max(0, self.escudo - dano)
        self.textos.append([f"-{dano}", ROBOT_X + 10, self.suelo - 24, px.ROJO, 0.0, 24])
        self.robot_estado, self.robot_t = "golpe", 0.3
        self.sonidos.sonar("golpe")
        self._explotar(ROBOT_X + 12, self.suelo - 8, [color, px.BLANCO], 14)
        self.temblor = max(self.temblor, 0.3)
        if self.escudo == 0:
            self.sonidos.sonar("alarma")

    def _golpear(self, b: Bicho, dano: int, x: float, y: float) -> None:
        if not b.vivo:
            return
        b.hp -= dano
        b.golpe = 0.12
        if b.hp > 0:
            if b.coraza:
                b.coraza = False
                self.sonidos.sonar("metal")
                self._explotar(x, y, [px.PLATA, px.GRIS, px.BLANCO], 22, 60)
                self.temblor = max(self.temblor, 0.12)
            return
        self._morir(b)

    def _morir(self, b: Bicho) -> None:
        b.estado = "muriendo"
        cx, cy = b.centro, self._y(b) + b.tam / 2
        self.caidos_turno += 1
        self.sonidos.sonar("explosion")
        self._explotar(cx, cy, px.rampa_de(b.nombre) + [px.BLANCO, px.AMARILLO], 30 + b.tam * 2, 55 + b.tam * 2)
        self.destellos.append([cx, cy, 0.0, 3 + b.tam // 4])
        self.temblor = max(self.temblor, 0.12 + b.tam / 120)
        grito = random.choice(("¡PUM!", "¡ZAS!", "¡CRAC!", "¡BUM!", "¡PLAF!"))
        self.textos.append([grito, cx, cy - b.tam / 2 - 4, px.AMARILLO, 0.0, 16 + b.tam])
        if self.arma[1] in ("cohete", "orbital", "plasma", "rayo"):
            self.fogonazo = 0.08
        for angulo in b.crias:
            x = cx + math.cos(angulo + self.t * 3) * (b.tam / 2 + 5)
            y = cy + math.sin(angulo + self.t * 3) * 4 - 4
            self._explotar(x, y, [px.LIMA, px.AMARILLO], 10, 40)
        if b.habilidad == "dividir":
            for lado in (-1, 1):
                self.sueltas.append([cx, cy, lado * 45.0, -55.0, 0.0, b.nombre])

    def _explotar(self, x: float, y: float, colores: list[tuple], cantidad: int = 26, fuerza: float = 75) -> None:
        for _ in range(cantidad):
            angulo = random.uniform(0, math.tau)
            v = random.uniform(15, fuerza)
            self.chispas.append([x, y, math.cos(angulo) * v, math.sin(angulo) * v - 25, random.uniform(0.35, 0.85), random.choice(colores)])

    # Bucle

    def _y(self, b: Bicho) -> float:
        y = self.suelo - b.tam - 1 - b.fila * 6
        if b.vivo:
            y -= abs(math.sin(self.t * (9 if b.habilidad == "rapido" else 4) + b.fase)) * 2
        if self.perfil.escenario == "exterior":
            y -= 10 + math.sin(self.t * 1.6 + b.fase) * 4
        return y

    def actualizar(self, dt: float) -> None:
        self.t += dt
        self.banner += dt
        if self.robot_x < ROBOT_X:
            self.robot_x = min(ROBOT_X, self.robot_x + 60 * dt)
            self.robot_estado = "andar"
        elif self.robot_t <= 0:
            self.robot_estado = "quieto"
        self.robot_t -= dt
        for b in self.bichos:
            b.golpe = max(0.0, b.golpe - dt)
            b.visto = max(0.0, b.visto - dt)
            if b.habilidad == "mutar" and b.vivo:
                forma = int(self.t / 2.2 + b.fase) % 3
                if forma != b.forma:
                    b.forma, b.golpe = forma, 0.1
            if b.estado == "vivo":
                b.x += (b.destino - b.x) * min(1.0, dt * (6 if b.habilidad == "rapido" else 2.5))
            elif b.estado == "muriendo":
                b.muerte += dt
                if b.muerte > 0.25:
                    b.estado = "muerto"
            if b.ataque:
                self._animar_ataque(b, dt)
        self._mover_disparos(dt)
        for s in list(self.sueltas):
            s[0] += s[2] * dt
            s[1] += s[3] * dt
            s[3] += 200 * dt
            s[4] += dt
            if s[4] > 0.45:
                self.sueltas.remove(s)
                self._explotar(s[0], s[1], px.rampa_de(s[5]) + [px.BLANCO], 14, 45)
                self.sonidos.sonar("golpe")
        for d in list(self.destellos):
            d[2] += dt
            if d[2] > 0.3:
                self.destellos.remove(d)
        for c in list(self.chispas):
            c[0] += c[2] * dt
            c[1] += c[3] * dt
            c[3] += 160 * dt
            c[4] -= dt
            if c[4] <= 0:
                self.chispas.remove(c)
        if self.accion:
            self.t_accion += dt
            tipo, b = self.accion
            duracion = {"disparar": 0.5, "atacar": 0.75, "revelar": 0.45, "aparece": 0.45}[tipo]
            propios = any(d["objetivo"] is not None for d in self.disparos)
            if self.t_accion >= duracion and not propios and not (b.ataque and tipo == "atacar"):
                self.accion = None
                if tipo == "disparar" and b.vivo:
                    self.acciones.insert(0, ("disparar", b))
        elif self.acciones:
            self._empezar()
        elif self.caidos_turno >= 2 and not self.disparos:
            self.combo = [f"COMBO ×{self.caidos_turno}", 0.0]
            self.sonidos.sonar("combo")
            self.caidos_turno = 0
        if self.combo:
            self.combo[1] += dt
            if self.combo[1] > 1.6:
                self.combo = None
        vivos = [b for b in self.bichos if b.vivo and not b.oculto]
        self.alerta += ((1.0 if vivos else 0.0) - self.alerta) * min(1.0, dt * 2)
        self.temblor = max(0.0, self.temblor - dt)
        self.fogonazo = max(0.0, self.fogonazo - dt)
        for texto in list(self.textos):
            texto[4] += dt
            if texto[4] > 0.9:
                self.textos.remove(texto)

    def _animar_ataque(self, b: Bicho, dt: float) -> None:
        a = b.ataque
        a["t"] += dt
        color = px.rampa_de(b.nombre)[1]
        if a["tipo"] == "embestir" and not a["hecho"] and a["t"] > 0.22:
            a["hecho"] = True
            self._herir(a["dano"], color)
        elif a["tipo"] == "saltar" and not a["hecho"] and a["t"] > 0.32:
            a["hecho"] = True
            self._herir(a["dano"], color)
            self.temblor = max(self.temblor, 0.4)
        elif a["tipo"] == "laser" and not a["hecho"] and a["t"] > 0.35:
            a["hecho"] = True
            self.sonidos.sonar("rayo")
            self._herir(a["dano"], px.ROJO)
        if a["t"] > {"embestir": 0.45, "saltar": 0.65, "laser": 0.6}[a["tipo"]]:
            b.ataque = None

    def _mover_disparos(self, dt: float) -> None:
        for d in list(self.disparos):
            if d["retraso"] > 0:
                d["retraso"] -= dt
                continue
            d["t"] += dt
            tipo, objetivo = d["tipo"], d["objetivo"]
            if tipo in ("laser", "doble", "rafaga", "plasma"):
                d["x"] += (240 if tipo == "plasma" else 340) * dt
                if objetivo and d["x"] >= objetivo.x + 2:
                    self.disparos.remove(d)
                    self._golpear(objetivo, d["dano"], d["x"], d["y"])
                    if tipo == "plasma":
                        self.destellos.append([d["x"], d["y"], 0.0, 10])
            elif tipo == "cohete":
                avance = min(1.0, d["t"] / 0.45)
                destino = objetivo.centro if objetivo else d["x0"] + 200
                d["x"] = d["x0"] + (destino - d["x0"]) * avance
                d["y"] = d["y0"] - math.sin(avance * math.pi) * 16
                if random.random() < 0.6:
                    self.chispas.append([d["x"] - 3, d["y"], -20, 0, 0.25, random.choice((px.NARANJA, px.AMARILLO, px.GRIS))])
                if avance >= 1:
                    self.disparos.remove(d)
                    if objetivo:
                        self._golpear(objetivo, d["dano"], d["x"], d["y"])
                    self._explotar(d["x"], d["y"], [px.NARANJA, px.AMARILLO, px.BLANCO], 20, 60)
                    self.destellos.append([d["x"], d["y"], 0.0, 9])
            elif tipo == "rayo":
                if d["t"] > 0.06 and not d.get("hecho"):
                    d["hecho"] = True
                    if objetivo:
                        self._golpear(objetivo, d["dano"], objetivo.x + 2, d["y"])
                if d["t"] > 0.3:
                    self.disparos.remove(d)
            elif tipo == "orbital":
                destino_y = self._y(objetivo) + objetivo.tam / 2 if objetivo else self.suelo
                d["y"] += 420 * dt
                if d["y"] >= destino_y:
                    self.disparos.remove(d)
                    if objetivo:
                        self._golpear(objetivo, d["dano"], d["x"], destino_y)
                    self._explotar(d["x"], destino_y, [px.AGUA, px.BLANCO, px.CELESTE], 16, 55)
                    self.destellos.append([d["x"], destino_y, 0.0, 7])
            elif tipo in ("baba", "cria"):
                d["x"] -= d.get("v", 200) * dt
                if tipo == "cria":
                    d["y"] += math.sin(d["t"] * 18) * 0.8
                if d["x"] <= ROBOT_X + 12:
                    self.disparos.remove(d)
                    self._herir(d["dano"], d.get("color", px.LIMA))

    # Dibujo

    def dibujar(self, s: pygame.Surface, escena: pygame.Rect, bocadillo: bool, probando: bool, resultado) -> None:
        baja = px.sala(self.t, self.alerta, self.perfil.escenario)
        exterior = self.perfil.escenario == "exterior"
        for b in self.bichos:
            if b.estado != "muerto":
                px.sombra_suelo(baja, int(b.centro), max(8, b.tam - (6 if exterior else 0)))
        px.sombra_suelo(baja, int(self.robot_x + 10), 16)
        for b in sorted(self.bichos, key=lambda b: -b.fila):
            if b.estado != "muerto":
                self._dibujar_bicho(baja, b)
        self._dibujar_robot(baja, exterior)
        self._dibujar_disparos(baja)
        for x, y, vx, vy, edad, nombre in self.sueltas:
            baja.blit(px.monstruo(nombre, int(edad * 8) % 2, False, 8), (int(x) - 5, int(y) - 5))
        for x, y, edad, tam in self.destellos:
            radio = int(tam * 0.4 + edad * tam * 10)
            pygame.draw.circle(baja, px.BLANCO if edad < 0.1 else px.AMARILLO, (int(x), int(y)), radio, 1 if edad > 0.08 else 0)
        for c in self.chispas:
            if 0 <= c[0] < px.ANCHO_SALA and 0 <= c[1] < px.ALTO_SALA:
                baja.set_at((int(c[0]), int(c[1])), c[5])
        if self.perfil.habilidad == "invisible":
            self._oscuridad(baja)
        grande = px.ampliar(baja)
        dx = int(math.sin(self.temblor * 70) * 10 * self.temblor)
        dy = int(math.cos(self.temblor * 53) * 6 * self.temblor)
        s.blit(grande, (escena.x + dx, escena.y + dy))
        if self.fogonazo > 0:
            capa = pygame.Surface(escena.size, pygame.SRCALPHA)
            capa.fill((255, 255, 255, int(140 * self.fogonazo / 0.08)))
            s.blit(capa, escena.topleft)
        for texto, x, y, color, edad, tam in self.textos:
            fuente = px.letra(16 if tam < 26 else 24, "titulo")
            px.texto_con_sombra(s, texto, fuente, color, (escena.x + int(x * 4), escena.y + int((y - edad * 10) * 4)), centro=True)
        pygame.draw.rect(s, px.K, (0, escena.bottom, s.get_width(), 4))
        self._etiquetas(s, escena, bocadillo and not probando and not self.ocupado, resultado)
        if probando:
            texto = "Cargando el cañón…" + "." * (int(self.t * 3) % 3)
            px.texto_con_sombra(s, texto, px.letra(22), px.AGUA, (escena.x + ROBOT_X * 4, escena.y + 40))
        elif not [b for b in self.bichos if b.estado != "muerto"] and resultado and not self.ocupado:
            px.texto_con_sombra(s, "SALA LIMPIA", px.letra(24, "titulo"), px.VERDE, (escena.centerx + 80, escena.y + 150),
                                desplazamiento=3, centro=True)
        self._dibujar_combo(s, escena)

    def _dibujar_bicho(self, baja: pygame.Surface, b: Bicho) -> None:
        img = b.imagen(self.t)
        x, y = b.x, self._y(b)
        if b.estado == "muriendo":
            w, h = img.get_size()
            img = pygame.transform.scale(img, (w + int(b.muerte * 40), max(1, h - int(b.muerte * 60))))
            y += b.muerte * 30
        a = b.ataque
        if a:
            if a["tipo"] == "embestir":
                avance = math.sin(math.pi * min(1.0, a["t"] / 0.45))
                x -= avance * (x - ROBOT_X - 22) * 0.8
            elif a["tipo"] == "saltar":
                avance = min(1.0, a["t"] / 0.65)
                x -= math.sin(math.pi * avance) * (x - ROBOT_X - 20)
                y -= math.sin(math.pi * avance) * 18
            elif a["tipo"] == "laser":
                ojo = (int(x + 1), int(y + b.tam * 0.4))
                if a["t"] < 0.35:
                    pygame.draw.circle(baja, px.ROJO, ojo, 1 + int(a["t"] * 8))
                    pygame.draw.circle(baja, px.AMARILLO, ojo, 1)
                elif a["t"] < 0.55:
                    pygame.draw.line(baja, px.ROJO, ojo, (ROBOT_X + 14, ojo[1]), 3)
                    pygame.draw.line(baja, px.AMARILLO, ojo, (ROBOT_X + 14, ojo[1]), 1)
        if b.habilidad == "rapido" and b.vivo:
            x += math.sin(self.t * 13 + b.fase) * 2
        baja.blit(img, (int(x), int(y)))
        for i, angulo in enumerate(b.crias if b.vivo else []):
            cx = b.centro + math.cos(angulo + self.t * 3) * (b.tam / 2 + 5)
            cy = y + b.tam / 2 + math.sin(angulo + self.t * 3) * 4 - 4
            baja.blit(px.monstruo(b.nombre + f"-cria{i}", int(self.t * 10) % 2, b.oculto, 8), (int(cx) - 5, int(cy) - 5))

    def _dibujar_robot(self, baja: pygame.Surface, exterior: bool) -> None:
        robot = px.robot(self.robot_estado, self.t)
        bote = 1 if self.robot_estado == "quieto" and int(self.t * 2) % 2 else 0
        y = self.suelo - 19 + bote
        if exterior:
            y = self.suelo - 30 + int(math.sin(self.t * 2) * 2)
            for k in range(3):
                color = (px.AMARILLO, px.NARANJA, px.ROJO)[(k + int(self.t * 20)) % 3]
                baja.set_at((int(self.robot_x) + 7 + k % 2, y + 20 + k), color)
        baja.blit(robot, (int(self.robot_x), y))

    def _dibujar_disparos(self, baja: pygame.Surface) -> None:
        for d in self.disparos:
            if d["retraso"] > 0:
                continue
            x, y = int(d["x"]), int(d["y"])
            tipo = d["tipo"]
            if tipo in ("laser", "doble", "rafaga"):
                pygame.draw.rect(baja, px.VERDEAZUL, (x - 12, y - 1, 12, 3))
                pygame.draw.line(baja, px.AGUA, (x - 11, y), (x, y))
                pygame.draw.rect(baja, px.BLANCO, (x - 2, y - 1, 3, 3))
            elif tipo == "plasma":
                radio = 4 + int(math.sin(d["t"] * 30) * 1.5)
                pygame.draw.circle(baja, px.CELESTE, (x, y), radio + 1)
                pygame.draw.circle(baja, px.AGUA, (x, y), radio)
                pygame.draw.circle(baja, px.BLANCO, (x, y), 2)
            elif tipo == "cohete":
                pygame.draw.rect(baja, px.K, (x - 4, y - 2, 7, 4))
                pygame.draw.rect(baja, px.PLATA, (x - 3, y - 1, 5, 2))
                baja.set_at((x + 2, y - 1), px.ROJO)
                baja.set_at((x - 5, y), px.AMARILLO)
            elif tipo == "rayo" and d["objetivo"]:
                destino = int(d["objetivo"].x + 2)
                grosor = 5 if d["t"] < 0.15 else 3
                pygame.draw.line(baja, px.CELESTE, (x, y), (destino, y), grosor)
                pygame.draw.line(baja, px.BLANCO, (x, y), (destino, y), 1)
            elif tipo == "orbital":
                pygame.draw.line(baja, px.AGUA, (x, 0), (x, y), 3)
                pygame.draw.line(baja, px.BLANCO, (x, 0), (x, y), 1)
            elif tipo == "baba":
                lado = 5 if d.get("gorda") else 4
                pygame.draw.rect(baja, px.K, (x - 1, y - 1, lado, lado))
                pygame.draw.rect(baja, d["color"], (x, y, lado - 2, lado - 2))
            elif tipo == "cria":
                baja.blit(px.monstruo(d["nombre"] + "-cria0", int(d["t"] * 12) % 2, False, 8), (x - 5, y - 5))

    def _oscuridad(self, baja: pygame.Surface) -> None:
        """Todo a oscuras menos la linterna del robot y lo que brilla: disparos y explosiones."""
        sombra = pygame.Surface(baja.get_size(), pygame.SRCALPHA)
        sombra.fill((6, 6, 14, 225))
        origen = (int(self.robot_x) + 18, self.suelo - 7)
        for alfa, abre in ((150, 30), (90, 22), (40, 14)):
            pygame.draw.polygon(sombra, (6, 6, 14, alfa), [origen, (origen[0] + 150, origen[1] - abre), (origen[0] + 150, origen[1] + abre)])
        pygame.draw.circle(sombra, (6, 6, 14, 120), (int(self.robot_x) + 10, self.suelo - 10), 16)
        luces = [(d["x"], d["y"], 18) for d in self.disparos if d["retraso"] <= 0] + [(x, y, 26) for x, y, _, _ in self.destellos]
        luces += [(b.centro, self._y(b) + b.tam / 2, b.tam) for b in self.bichos if b.visto > 0 and b.vivo]
        for x, y, r in luces:
            for alfa, factor in ((120, 1.0), (40, 0.6)):
                pygame.draw.circle(sombra, (6, 6, 14, alfa), (int(x), int(y)), int(r * factor))
        baja.blit(sombra, (0, 0))
        for b in self.bichos:
            if b.vivo:
                y = int(self._y(b) + b.tam * 0.4)
                for ox in (0.32, 0.6):
                    baja.set_at((int(b.x + b.tam * ox), y), px.ROJO)

    def _etiquetas(self, s: pygame.Surface, escena: pygame.Rect, bocadillo: bool, resultado) -> None:
        vivos = [b for b in self.bichos if b.vivo]
        delante = sorted([b for b in vivos if not b.oculto], key=lambda b: b.x)
        hueco = 4 * ((230 - 100) / max(1, len(delante))) + 40
        fuente = px.letra(18)
        for i, b in enumerate(delante):
            texto = fuente.render(_cortar(nombre_visible(b.nombre), fuente, max(60, int(hueco))), False, px.BLANCO)
            x = escena.x + int(b.centro * 4)
            y = escena.y + self.suelo * 4 + 4 + (i % 2) * 22 * (len(delante) > 2)
            caja = texto.get_rect(midtop=(x, y)).inflate(10, 4)
            caja.bottom = min(caja.bottom, escena.bottom - 2)
            pygame.draw.rect(s, px.K, caja)
            s.blit(texto, texto.get_rect(center=caja.center))
        for b in [b for b in vivos if b.oculto]:
            x = escena.x + int(b.centro * 4)
            y = escena.y + int(self._y(b)) * 4 - 14
            px.texto_con_sombra(s, "?", px.letra(16, "titulo"), px.ROJO, (x, y), centro=True)
        if bocadillo and delante:
            primero = next((b for b in delante if b.mensaje), None)
            if primero:
                self._bocadillo(s, escena, primero, resultado)

    def _bocadillo(self, s: pygame.Surface, escena: pygame.Rect, b: Bicho, resultado) -> None:
        lineas = [l for l in b.mensaje.splitlines() if l.strip()][:3]
        if resultado and resultado.problema:
            m = re.search(r"línea (\d+)", resultado.problema)
            lineas = ["¡Tu código no arranca!", f"Mira la línea {m[1]}." if m else "Mira la consola."]
        if not lineas:
            return
        fuente = px.letra(20)
        lineas = [_cortar(l, fuente, 330) for l in lineas]
        ancho = max(fuente.size(l)[0] for l in lineas) + 24
        alto = len(lineas) * 20 + 14
        x = escena.x + int(b.centro * 4)
        caja = pygame.Rect(0, 0, ancho, alto)
        caja.midbottom = (x, escena.y + int(self._y(b)) * 4 - 20)
        caja.clamp_ip(pygame.Rect(8, escena.y + 6, s.get_width() - 16, escena.h))
        pygame.draw.rect(s, px.K, caja.inflate(6, 6))
        pygame.draw.rect(s, px.BLANCO, caja)
        punta = [(x - 8, caja.bottom), (x + 8, caja.bottom), (x, caja.bottom + 12)]
        pygame.draw.polygon(s, px.K, [(a, c + 3) for a, c in punta])
        pygame.draw.polygon(s, px.BLANCO, punta)
        for i, linea in enumerate(lineas):
            color = px.VERDEAZUL if linea.startswith("esperaba") else (px.ROJO if linea.startswith("sale") else px.K)
            s.blit(fuente.render(linea, False, color), (caja.x + 12, caja.y + 7 + i * 20))

    def _dibujar_combo(self, s: pygame.Surface, escena: pygame.Rect) -> None:
        if not self.combo:
            return
        texto, t = self.combo
        escala = 1.0 + max(0.0, 0.35 - t) * 2
        img = px.letra(32, "titulo").render(texto, False, px.AMARILLO)
        img = pygame.transform.scale(img, (int(img.get_width() * escala), int(img.get_height() * escala)))
        sombra = px.letra(32, "titulo").render(texto, False, px.K)
        sombra = pygame.transform.scale(sombra, img.get_size())
        if t > 1.2:
            img.set_alpha(int(255 * (1.6 - t) / 0.4))
            sombra.set_alpha(img.get_alpha())
        centro = (escena.centerx + 40, escena.y + 70 - int(t * 10))
        s.blit(sombra, sombra.get_rect(center=(centro[0] + 4, centro[1] + 4)))
        s.blit(img, img.get_rect(center=centro))

    def dibujar_banner(self, s: pygame.Surface, escena: pygame.Rect, titulo: str, subtitulo: str) -> None:
        t = self.banner
        if t > 2.6:
            return
        entrada = min(1.0, t / 0.3)
        salida = max(0.0, (t - 2.2) / 0.4)
        x = int(-600 + 600 * entrada + 1400 * salida)
        franja = pygame.Rect(0, escena.y + 96, s.get_width(), 92)
        capa = pygame.Surface(franja.size, pygame.SRCALPHA)
        capa.fill((10, 12, 24, 200))
        s.blit(capa, franja.topleft)
        pygame.draw.rect(s, px.AMARILLO, (0, franja.y, s.get_width(), 3))
        pygame.draw.rect(s, px.AMARILLO, (0, franja.bottom - 3, s.get_width(), 3))
        px.texto_con_sombra(s, titulo, px.letra(16, "titulo"), px.AMARILLO, (escena.centerx + x, franja.y + 22), centro=True)
        px.texto_con_sombra(s, subtitulo.upper(), px.letra(32, "titulo"), px.BLANCO, (escena.centerx + x, franja.y + 58),
                            desplazamiento=4, centro=True)


def _cortar(texto: str, fuente: pygame.font.Font, ancho: int) -> str:
    if fuente.size(texto)[0] <= ancho:
        return texto
    while texto and fuente.size(texto + "…")[0] > ancho:
        texto = texto[:-1]
    return texto + "…"
