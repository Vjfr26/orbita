"""La sala de combate: cada prueba que falla es un bicho; guardar el código es disparar."""
import math
import queue
import re
import shutil
import subprocess
import threading
import time
from pathlib import Path

import pygame

from .. import espacio, luna, practica, pruebas
from ..progreso import ESCUDO, estrellas_combate
from . import pixel as px
from .combate import ROBOT_X, Combate, nombre_visible
from .editor import Editor
from .jefes import CombateJefe, es_jefe, ficha_de
from .perfiles import arma_de, perfil_de
from .tema import ALTO, ANCHO, parrafo

ESCENA = pygame.Rect(0, 48, ANCHO, px.ALTO_SALA * px.ESCALA)
MISION = pygame.Rect(16, 346, 496, 250)
CONSOLA = pygame.Rect(16, 606, 496, 136)
EDITOR = pygame.Rect(528, 346, 736, 446)
VIGILAR_CADA = 0.4
ESPERA_TRAS_GUARDAR = 0.35
RECURSOS = Path(__file__).parent.parent / "recursos"
FONDO_PANEL = (20, 24, 42)


def linea_del_fallo(resultado: pruebas.Resultado | None, archivo: str) -> int | None:
    """La línea (desde 0) del archivo del jugador donde se paró el primer fallo, si la hay."""
    if not resultado:
        return None
    if resultado.problema:
        m = re.search(r"\((\S+\.py), línea (\d+)\)", resultado.problema)
        return int(m[2]) - 1 if m and m[1] == archivo else None
    fallo = resultado.primer_fallo
    if fallo and fallo.donde:
        m = re.match(r"(\S+\.py), línea (\d+)", fallo.donde)
        if m and m[1] == archivo:
            return int(m[2]) - 1
    return None


class Dialogo:
    """Caja de texto de Luna, letra a letra."""

    def __init__(self, texto: str, arriba: bool, espera: str = "seguir") -> None:
        self.texto = texto.replace("`", "").replace("**", "")
        self.arriba, self.espera = arriba, espera
        self.t = 0.0
        self.sonadas = 0
        self.lineas = _envolver_parrafos(self.texto, px.letra(24), ANCHO - 300 - 140)[:3]

    @property
    def completo(self) -> bool:
        return self.t * 50 >= sum(len(l) + 1 for l in self.lineas)

    def rect(self) -> pygame.Rect:
        return pygame.Rect(150, 64 if self.arriba else ALTO - 172, ANCHO - 300, 112)

    def dibujar(self, s: pygame.Surface, dt: float, sonidos, avatar) -> None:
        self.t += dt
        r = self.rect()
        px.marco(s, r, (14, 16, 30), px.CELESTE, px.AGUA)
        if avatar:
            s.blit(avatar, (r.x + 18, r.y + 20))
            pygame.draw.rect(s, px.K, (r.x + 16, r.y + 18, avatar.get_width() + 4, avatar.get_height() + 4), 2)
        x = r.x + 112
        px.texto_con_sombra(s, "LUNA", px.letra(16, "titulo"), px.AGUA, (x, r.y + 14))
        visibles = int(self.t * 50)
        if visibles // 3 > self.sonadas and not self.completo:
            self.sonadas = visibles // 3
            sonidos.sonar("blip")
        quedan = visibles
        for i, linea in enumerate(self.lineas):
            if quedan <= 0:
                break
            s.blit(px.letra(24).render(linea[:quedan], False, px.BLANCO), (x, r.y + 38 + i * 24))
            quedan -= len(linea) + 1
        if self.completo:
            if self.espera == "seguir":
                if int(self.t * 2) % 2:
                    texto = px.letra(19).render("Intro o clic para seguir  ·  Esc salta la guía", False, px.PLATA)
                    s.blit(texto, (r.right - texto.get_width() - 18, r.bottom - 26))
            elif self.espera in ("guardar", "ejecutar"):
                aviso = "Esperando a que guardes con Ctrl+S…" if self.espera == "guardar" else "Pulsa Ctrl+S para ejecutarlo…"
                texto = px.letra(19).render(aviso, False, px.AMARILLO)
                s.blit(texto, (r.right - texto.get_width() - 18, r.bottom - 26))


class Victoria:
    def __init__(self, sala, recompensa, siguiente: tuple[str, object] | None) -> None:
        self.sala, self.r = sala, recompensa
        self.t = 0.0
        self.sonadas = 0
        app = sala.app
        self.rect = pygame.Rect(0, 0, 640, 430)
        self.rect.center = (ANCHO // 2, ALTO // 2)
        r = self.rect
        self.botones = []
        quedarse = ("Seguir mejorando" if recompensa.estrellas < 3 else "Quedarme aquí", self.cerrar)
        fila = [siguiente, quedarse] if siguiente and recompensa.estrellas >= 2 else [quedarse, siguiente]
        fila = [b for b in fila if b] + [("Práctica" if sala.sesion else "Estación", sala.volver)]
        anchos = [230, 196, 130][:len(fila)]
        x = r.centerx - (sum(anchos) + 16 * (len(fila) - 1)) // 2
        for i, ((texto, accion), ancho) in enumerate(zip(fila, anchos)):
            color = (px.VERDE if accion is not self.cerrar else px.AZUL) if i == 0 else px.GRAFITO
            self.botones.append(px.BotonPixel(texto, pygame.Rect(x, r.bottom - 78, ancho, 48), accion, color))
            x += ancho + 16
        app.sonidos.sonar("victoria" if recompensa.estrellas >= 2 else "reparado")

    def cerrar(self) -> None:
        self.sala.victoria = None

    def evento(self, e: pygame.event.Event) -> None:
        if self.t < 1.4:
            return
        for b in self.botones:
            if b.evento(e, self.sala.app.sonidos):
                return
        if e.type == pygame.KEYDOWN and e.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            self.botones[0].accion()

    def dibujar(self, s: pygame.Surface, dt: float) -> None:
        self.t += dt
        velo = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
        velo.fill((10, 12, 24, int(190 * min(1.0, self.t / 0.3))))
        s.blit(velo, (0, 0))
        r = self.rect.copy()
        escala = min(1.0, self.t / 0.25)
        r.h = max(8, int(self.rect.h * escala))
        r.center = self.rect.center
        completo = self.r.estrellas >= 2
        color = px.VERDE if completo else px.AMARILLO
        px.marco(s, r, (16, 20, 36), color, px.mezclar(color, px.BLANCO, 0.4))
        if self.t < 0.3:
            return
        jefe = self.sala.jefe
        titulo = "¡SALA LIMPIA!" if completo else "A MEDIAS"
        sub = "No queda ni un bicho, ni a la vista ni escondido." if completo else "Caen los de delante, pero quedan bichos escondidos."
        if self.sala.ticket.es_de_pruebas:
            sub = "Tus pruebas pillan todas las versiones rotas." if completo else "Tus pruebas pasan, pero alguna versión rota se escapa."
        if jefe:
            titulo = "¡JEFE DERROTADO!" if not self.sala.combate.vivas else "¡TOCADO!"
            if titulo == "¡TOCADO!":
                sub = f"{jefe.nombre} sigue en pie: le quedan trozos escondidos."
            elif completo:
                sub = f"{jefe.nombre} ya no da guerra. El sector es tuyo."
        px.texto_con_sombra(s, titulo, px.letra(32, "titulo"), color, (r.centerx, r.y + 52), desplazamiento=4, centro=True)
        px.texto_con_sombra(s, sub, px.letra(22), px.PLATA, (r.centerx, r.y + 92), centro=True)
        robot = px.ampliar(px.robot("disparo" if int(self.t * 4) % 2 else "quieto", self.t), 4)
        salto = int(abs(math.sin(self.t * 6)) * 14) if completo else 0
        s.blit(robot, (r.x + 40, r.y + 150 - salto))
        for k in range(3):
            momento = 0.5 + k * 0.35
            x = r.x + 236 + k * 140
            y = r.y + 175
            gana = k < self.r.estrellas and self.t >= momento
            if gana and self.sonadas <= k:
                self.sonadas = k + 1
                self.sala.app.sonidos.sonar("estrella")
                self.sala.app.particulas.estallido(x, y, px.AMARILLO, 24, 220)
            tam = 22 + (int(8 * max(0.0, 1 - (self.t - momento) / 0.3)) if gana else 0)
            _estrella(s, (x, y), tam, px.AMARILLO if gana else px.GRAFITO)
            motivo = ["Pruebas visibles", "Pruebas ocultas" if not self.sala.ticket.es_de_pruebas else "Mutantes", "Escudo en pie"][k]
            img = px.letra(19).render(motivo, False, px.BLANCO if k < self.r.estrellas else px.GRIS)
            s.blit(img, img.get_rect(center=(x, y + 40)))
        if self.t > 1.3:
            mostrada = int(self.r.xp * min(1.0, (self.t - 1.3) / 0.6))
            texto = f"+{mostrada} XP" if self.r.xp else "Ya tenías estas estrellas"
            px.texto_con_sombra(s, texto, px.letra(24 if self.r.xp else 16, "titulo"), px.AGUA if self.r.xp else px.PLATA,
                                (r.centerx + 60, r.y + 270), centro=True)
            if self.r.rango_nuevo:
                arma = arma_de(self.sala.app.progreso.xp)[0]
                px.texto_con_sombra(s, f"Nuevo rango: {self.r.rango_nuevo} · arma: {arma}", px.letra(24), px.AMARILLO,
                                    (r.centerx + 60, r.y + 304), centro=True)
        if self.t > 1.4:
            for b in self.botones:
                b.dibujar(s)


def _estrella(s: pygame.Surface, centro: tuple[int, int], radio: int, color: tuple) -> None:
    cx, cy = centro
    puntos = []
    for i in range(10):
        angulo = -math.pi / 2 + i * math.pi / 5
        rr = radio if i % 2 == 0 else radio * 0.45
        puntos.append((round(cx + rr * math.cos(angulo)), round(cy + rr * math.sin(angulo))))
    pygame.draw.polygon(s, px.K, [(x + 3, y + 3) for x, y in puntos])
    pygame.draw.polygon(s, color, puntos)
    pygame.draw.polygon(s, px.K, puntos, 2)


class Sala:
    def __init__(self, app, ticket, sector, sesion: practica.Sesion | None = None) -> None:
        self.app, self.ticket, self.sector, self.sesion = app, ticket, sector, sesion
        self.volver = app.ir_a_practica if sesion else app.ir_a_estacion
        self.carpeta = espacio.preparar(ticket)
        self.registro = app.progreso.registro(ticket)
        self.registro.pop("inicio", None)
        self.perfil = perfil_de(ticket.sector, sesion.tema if sesion else "", app.sectores)
        self.jefe = ficha_de(ticket.sector) if not sesion and es_jefe(ticket, sector) else None
        clase = CombateJefe if self.jefe else Combate
        self.combate = clase(self.perfil, arma_de(app.progreso.xp), app.sonidos, self.registro.get("escudo", ESCUDO))
        self.abierta_en = time.monotonic()
        self.editor = Editor(EDITOR.copy(), espacio.editable(ticket))
        self.t = 0.0
        self.resultado: pruebas.Resultado | None = None
        self.probando = False
        self.cola_hilos: queue.Queue = queue.Queue()
        self.huella = espacio.huella(ticket)
        self.cambio_en: float | None = None
        self.mirado_en = 0.0
        self.ejecuciones = 0
        self.mejor = app.progreso.estrellas(ticket)
        self.victoria: Victoria | None = None
        self.victoria_pendiente = None
        self.aviso = ""
        self.confirmar_reinicio = 0.0
        self.desplazamiento_mision = 0
        self.dialogo: Dialogo | None = None
        self.pensando = False
        self.avatar = px.retrato(str(RECURSOS / "luna.png"), 24)
        self.guia = 0 if (ticket.id == "ORB-101" and not sesion and not self.registro.get("guia_vista")) else None
        abajo = ALTO - 50
        self.botones = [
            px.BotonPixel("‹ Práctica" if sesion else "‹ Estación", pygame.Rect(10, 8, 138, 32), self.volver, px.GRAFITO, 20),
            px.BotonPixel("Abrir en VS Code", pygame.Rect(16, abajo, 168, 40), self.abrir_editor, px.AZUL, 20),
            px.BotonPixel("Pista de Luna", pygame.Rect(196, abajo, 150, 40), self.pedir_pista, px.VERDEAZUL, 20),
            px.BotonPixel("Empezar de cero", pygame.Rect(358, abajo, 154, 40), self.reiniciar, px.ROJO, 20),
        ]
        app.sonidos.sonar("alarma")
        self.probar(contar=False)

    escribe = True   # aquí la M es una letra: la música se quita con Ctrl+M
    ROTULO_MISION = "MISIÓN"
    ZONA_MISION, ZONA_CONSOLA = MISION, CONSOLA

    @property
    def tema_musica(self) -> str | None:
        """La de combate, la del jefe en su sala, y silencio mientras suena la victoria."""
        if self.victoria:
            return None
        return "jefe" if self.jefe else "combate"

    @property
    def escudo(self) -> int:
        return self.combate.escudo

    @escudo.setter
    def escudo(self, valor: int) -> None:
        self.combate.escudo = valor

    @property
    def bichos(self):
        return self.combate.bichos

    @property
    def acciones(self):
        return self.combate.acciones

    @property
    def accion(self):
        return self.combate.accion

    @property
    def disparos(self):
        return self.combate.disparos

    # Acciones

    def segundos(self) -> float:
        return self.registro.get("segundos", 0.0) + (time.monotonic() - self.abierta_en)

    def salir(self) -> None:
        if self.editor.sucio:
            self.editor.guardar()
        self.registro["segundos"] = round(self.segundos(), 1)
        self.registro["escudo"] = self.escudo
        self.app.progreso.guardar()

    def abrir_editor(self) -> None:
        if self.editor.sucio:
            self.guardar()
        code = shutil.which("code")
        if not code:
            self.aviso = "No encuentro VS Code: escribe aquí mismo, en el editor de la derecha."
            return
        subprocess.Popen([code, str(self.carpeta), str(espacio.editable(self.ticket))], start_new_session=True,
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        self.aviso = "Abierto en VS Code. Cada vez que guardes allí, el robot dispara."

    def guardar(self) -> None:
        self.editor.guardar()
        self.huella = espacio.huella(self.ticket)
        self.app.sonidos.sonar("carga")
        self.probar()

    def probar(self, contar: bool = True) -> None:
        if self.probando:
            self.cambio_en = self.t
            return
        self.probando = True
        self.ejecuciones += 1 if contar else 0

        def trabajo() -> None:
            try:
                r = pruebas.ejecutar(self.ticket, self.carpeta)
            except Exception as e:
                r = pruebas.Resultado(problema=f"No se pudieron ejecutar las pruebas: {e}")
            self.cola_hilos.put(("resultado", r))

        threading.Thread(target=trabajo, daemon=True).start()

    def pedir_pista(self) -> None:
        if self.pensando:
            return
        self.pensando = True
        self.dialogo = Dialogo("Déjame mirar tu código…", arriba=True, espera="nada")
        codigo = self.editor.texto
        resultado = self.resultado

        def trabajo() -> None:
            self.cola_hilos.put(("pista", luna.pedir_pista(self.ticket, codigo, resultado)))

        threading.Thread(target=trabajo, daemon=True).start()

    def reiniciar(self) -> None:
        if time.monotonic() - self.confirmar_reinicio > 3:
            self.confirmar_reinicio = time.monotonic()
            self.aviso = "¿Seguro? Se pierde lo que has escrito. Pulsa otra vez para empezar de cero."
            return
        espacio.reiniciar(self.ticket)
        self.editor.cargar()
        self.huella = espacio.huella(self.ticket)
        self.registro["segundos"] = 0.0
        self.abierta_en = time.monotonic()
        self.escudo = ESCUDO
        self.registro["escudo"] = ESCUDO
        self.app.progreso.guardar()
        self.ejecuciones = 0
        escudo = self.combate.escudo
        self.combate.reiniciar()
        self.combate.escudo = escudo
        self.aviso = "Empiezas de cero: código, escudo y reloj."
        self.probar(contar=False)

    # Combate

    def _llego(self, r: pruebas.Resultado) -> None:
        self.probando = False
        primera = self.combate.primera
        self.resultado = r
        marca = linea_del_fallo(r, espacio.editable(self.ticket).name)
        if marca is not None and marca != self.editor.marca and marca not in range(self.editor.arriba, self.editor.arriba + self.editor._visibles()):
            self.editor.arriba = max(0, marca - 4)
        self.editor.marca = marca
        self.combate.llegar(r)
        self._estrellas(r)
        if self.guia == len(self.PASOS) - 1 and not primera:
            if not r.visibles_bien:
                self.dialogo = Dialogo("Todavía quedan bichos. Mira en la consola qué esperaba la prueba y qué ha salido, y vuelve a guardar.",
                                       arriba=True, espera="guardar")
            elif not self.victoria_pendiente:
                self._guia_tras_combate()

    def _estrellas(self, r: pruebas.Resultado) -> None:
        estrellas = estrellas_combate(r, self.escudo - self.combate.dano_pendiente())
        if self.editor.texto == self.ticket.leer("inicial.py") or espacio.leer_codigo(self.ticket) == self.ticket.leer("inicial.py"):
            estrellas = 0
        if estrellas > self.mejor:
            if self.sesion:
                recompensa = self.app.progreso.completar_practica(self.sesion, estrellas, self.segundos(), self.ejecuciones)
            else:
                recompensa = self.app.progreso.completar(self.ticket, estrellas, self.segundos(), self.ejecuciones, self.sector)
            self.mejor = estrellas
            self.victoria_pendiente = recompensa

    def _siguiente(self) -> tuple[str, object] | None:
        if self.sesion and self.sesion.modo == "generado":
            tema = self.sesion.tema
            return "Otro de este tema", lambda: self.app.abrir_sesion(practica.nuevo_ejercicio(tema))
        if self.sesion:
            return None
        siguiente = self.app.siguiente_de(self.ticket)
        return ("Siguiente ticket", lambda: self.app.abrir_ticket(siguiente)) if siguiente else None

    def _actualizar_combate(self, dt: float) -> None:
        self.combate.actualizar(dt)
        if self.victoria_pendiente and not self.combate.ocupado:
            self.victoria = Victoria(self, self.victoria_pendiente, self._siguiente())
            for logro in self.victoria_pendiente.logros:
                self.app.toasts.mostrar("Logro", logro, px.AMARILLO)
            if self.victoria_pendiente.rango_nuevo:
                self.app.sonidos.sonar("rango")
            self.victoria_pendiente = None
            self._guia_tras_combate()

    # Guía de la primera sala

    PASOS = [
        ("¡Alerta! Se han colado bugs en la consola de la estación. Cada bicho es una prueba que falla: tu trabajo es arreglar el código para que caigan.", "escena"),
        ("Arriba a la izquierda tienes la misión: lo que debe hacer el código. Los criterios son las reglas que comprueban los bichos.", "mision"),
        ("En la consola sale por qué falla el bicho de delante: esperaba «Hola, Ana!» y sale «Hola, !».", "consola"),
        ("Este es `saludo.py`. La línea 2 devuelve siempre «Hola, !». Escribe aquí mismo, en el editor, para que use el nombre.", "editor"),
        ("Cuando lo tengas, pulsa Ctrl+S: se guarda y tu robot dispara. Si algo sigue fallando, los bichos atacan al escudo.", "editor"),
    ]

    def _paso_guia(self) -> None:
        if self.guia is None:
            return
        if self.guia >= len(self.PASOS):
            return
        texto, zona = self.PASOS[self.guia]
        self.dialogo = Dialogo(texto, arriba=zona != "escena", espera="guardar" if self.guia == len(self.PASOS) - 1 else "seguir")
        if zona == "editor":
            self.editor.marca = 1

    def _zona_guia(self) -> pygame.Rect | None:
        if self.guia is None or self.guia >= len(self.PASOS) or not self.dialogo:
            return None
        return {"escena": ESCENA, "mision": MISION, "consola": CONSOLA, "editor": EDITOR}[self.PASOS[self.guia][1]]

    def _terminar_guia(self, texto: str | None = None) -> None:
        self.guia = None
        self.registro["guia_vista"] = True
        self.app.progreso.guardar()
        self.dialogo = Dialogo(texto, arriba=True, espera="seguir") if texto else None

    def _guia_tras_combate(self) -> None:
        if self.guia is None or self.guia < len(self.PASOS) - 1 or not self.resultado:
            return
        r = self.resultado
        if r.ocultas_bien:
            self._terminar_guia("¡Sala limpia! Así se juega cada ticket: lees, arreglas y Ctrl+S. Si prefieres VS Code, el botón de abajo abre el mismo archivo.")
        elif r.visibles_bien:
            self._terminar_guia("¡Bien! Pero había bichos escondidos: las sombras del fondo eran pruebas ocultas. Relee los criterios: espacios, mayúscula y nombre vacío.")

    # Bucle

    def evento(self, e: pygame.event.Event) -> None:
        if self.victoria:
            self.victoria.evento(e)
            return
        if self.dialogo and self.dialogo.espera == "seguir":
            if e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE and self.guia is not None:
                self._terminar_guia()
                return
            avanzar = (e.type == pygame.KEYDOWN and e.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE)) or \
                      (e.type == pygame.MOUSEBUTTONDOWN and e.button == 1)
            if avanzar:
                if not self.dialogo.completo:
                    self.dialogo.t = 99
                elif self.guia is not None:
                    self.guia += 1
                    self.dialogo = None
                    self._paso_guia()
                else:
                    self.dialogo = None
            if e.type in (pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN, pygame.TEXTINPUT):
                return
        if e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE:
            if self.dialogo and self.guia is not None:
                self._terminar_guia()
            elif self.dialogo:
                self.dialogo = None
            else:
                self.volver()
            return
        for b in self.botones:
            if b.evento(e, self.app.sonidos):
                return
        if e.type == pygame.MOUSEWHEEL and self.ZONA_MISION.collidepoint(pygame.mouse.get_pos()):
            self.desplazamiento_mision = max(0, self.desplazamiento_mision - e.y * 24)
            return
        respuesta = self._editor_activo().evento(e)
        if respuesta == "guardar":
            self.guardar()

    def _editor_activo(self) -> Editor:
        return self.editor

    def actualizar(self, dt: float) -> None:
        self.t += dt
        if self.guia is not None and self.dialogo is None and self.guia < len(self.PASOS) and self.resultado:
            self._paso_guia()
        if self.t - self.mirado_en > VIGILAR_CADA:
            self.mirado_en = self.t
            huella = espacio.huella(self.ticket)
            if huella != self.huella:
                self.huella = huella
                self.cambio_en = self.t
                if not self.editor.sucio:
                    self.editor.cargar()
                else:
                    self.aviso = "El archivo cambió fuera del juego; al guardar aquí se queda lo del editor."
        if self.cambio_en is not None and self.t - self.cambio_en > ESPERA_TRAS_GUARDAR and not self.probando:
            self.cambio_en = None
            self.probar()
        while not self.cola_hilos.empty():
            self._recibir(*self.cola_hilos.get())
        self._actualizar_combate(dt)

    def _recibir(self, tipo: str, dato) -> None:
        """Lo que llega de los hilos: el resultado de las pruebas o la pista de Luna."""
        if tipo == "pista":
            self.pensando = False
            self.dialogo = Dialogo(dato, arriba=True, espera="seguir")
        else:
            self._llego(dato)

    # Dibujo

    def dibujar(self, s: pygame.Surface, dt: float) -> None:
        s.fill((12, 14, 26))
        self._escena(s)
        self._hud(s)
        self._mision(s)
        self._consola(s)
        self._editor_activo().dibujar(s, dt)
        self._sobre_el_editor(s)
        for b in self.botones:
            b.dibujar(s)
        zona = self._zona_guia()
        if zona:
            velo = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
            velo.fill((8, 10, 20, 170))
            velo.fill((0, 0, 0, 0), zona.inflate(8, 8))
            s.blit(velo, (0, 0))
            if int(self.t * 3) % 2:
                pygame.draw.rect(s, px.AMARILLO, zona.inflate(10, 10), 3)
        if self.dialogo:
            self.dialogo.dibujar(s, dt, self.app.sonidos, self.avatar)
        if self.victoria:
            self.victoria.dibujar(s, dt)

    def _sobre_el_editor(self, s: pygame.Surface) -> None:
        pass

    def _escena(self, s: pygame.Surface) -> None:
        self.combate.dibujar(s, ESCENA, bocadillo=not self.dialogo, probando=self.probando, resultado=self.resultado)
        if self.sesion:
            titulo = f"{practica.NOMBRE_MODO[self.sesion.modo].upper()} · {self.sesion.tema.upper()}"
        else:
            titulo = f"SECTOR {self.ticket.sector} · {self.ticket.id}"
        if self.jefe:
            self.combate.dibujar_banner(s, ESCENA, f"{titulo} · JEFE DEL SECTOR", self.jefe.nombre)
        else:
            self.combate.dibujar_banner(s, ESCENA, titulo, self.perfil.pelea)

    def _hud(self, s: pygame.Surface) -> None:
        pygame.draw.rect(s, (18, 20, 36), (0, 0, ANCHO, 48))
        pygame.draw.rect(s, px.K, (0, 46, ANCHO, 2))
        x = 164
        px.texto_con_sombra(s, self.ticket.id, px.letra(16, "titulo"), px.BLANCO, (x, 18))
        x += px.letra(16, "titulo").size(self.ticket.id)[0] + 16
        tipo = {"bug": ("BUG", px.ROJO), "tarea": ("TAREA", px.AZUL), "pruebas": ("PRUEBAS", px.PURPURA),
                "rendimiento": ("RENDIMIENTO", px.NARANJA)}.get(self.ticket.tipo, (self.ticket.tipo.upper(), px.GRIS))
        etiqueta = px.letra(18).render(tipo[0], False, px.BLANCO)
        caja = pygame.Rect(x, 13, etiqueta.get_width() + 14, 22)
        pygame.draw.rect(s, px.K, caja.inflate(4, 4))
        pygame.draw.rect(s, tipo[1], caja)
        s.blit(etiqueta, etiqueta.get_rect(center=caja.center))
        # escudo
        ex = 470
        rotulo = px.texto_con_sombra(s, "ESCUDO", px.letra(16, "titulo"), px.AGUA if self.escudo > 30 else px.ROJO, (ex, 14))
        ex = rotulo.right - 64
        for i in range(10):
            lleno = self.escudo > i * 10
            color = px.VERDE if self.escudo > 60 else (px.AMARILLO if self.escudo > 30 else px.ROJO)
            if self.escudo <= 30 and int(self.t * 4) % 2 and lleno:
                color = px.NARANJA
            celda = pygame.Rect(ex + 76 + i * 20, 14, 16, 20)
            pygame.draw.rect(s, px.K, celda.inflate(4, 4))
            pygame.draw.rect(s, color if lleno else px.GRAFITO, celda)
            if lleno:
                pygame.draw.line(s, px.mezclar(color, px.BLANCO, 0.5), celda.topleft, (celda.right - 1, celda.y), 2)
        # arma
        arma = self.combate.arma[0]
        etiqueta_arma = px.letra(22).render(f"Arma: {arma}", False, px.AMARILLO)
        s.blit(etiqueta_arma, (ANCHO - 236 - etiqueta_arma.get_width(), 13))
        # reloj y estrellas
        segundos = self.segundos()
        reloj = f"{int(segundos // 60):02d}:{int(segundos % 60):02d}"
        px.texto_con_sombra(s, reloj, px.letra(16, "titulo"), px.BLANCO, (ANCHO - 108, 17))
        for k in range(3):
            _estrella(s, (ANCHO - 200 + k * 26, 24), 10, px.AMARILLO if k < self.mejor else px.GRAFITO)

    def _mision(self, s: pygame.Surface) -> None:
        r = self.ZONA_MISION
        px.marco(s, r, FONDO_PANEL)
        px.texto_con_sombra(s, self.ROTULO_MISION, px.letra(16, "titulo"), px.AMARILLO, (r.x + 14, r.y + 12))
        cumplido = bool(self.resultado and self.resultado.ocultas_bien)
        contenido = pygame.Rect(r.x + 8, r.y + 30, r.w - 16, r.h - 38)
        s.set_clip(contenido)
        y = contenido.y - self.desplazamiento_mision
        titulo = parrafo(self.ticket.titulo, 30, r.w - 32, px.BLANCO, px.AGUA, 28, "pixel")
        s.blit(titulo, (r.x + 14, y))
        y += titulo.get_height() + 6
        texto = parrafo(self.ticket.descripcion, 22, r.w - 32, (200, 210, 228), px.AGUA, 22, "pixel")
        s.blit(texto, (r.x + 14, y))
        y += texto.get_height() + 10
        for criterio in self.ticket.criterios:
            caja = pygame.Rect(r.x + 16, y + 4, 12, 12)
            pygame.draw.rect(s, px.K, caja.inflate(4, 4))
            pygame.draw.rect(s, px.VERDE if cumplido else px.GRAFITO, caja)
            if cumplido:
                pygame.draw.lines(s, px.BLANCO, False, [(caja.x + 2, caja.y + 6), (caja.x + 5, caja.y + 9), (caja.x + 10, caja.y + 2)], 2)
            linea = parrafo(criterio, 21, r.w - 56, px.BLANCO if not cumplido else px.LIMA, px.AGUA, 20, "pixel")
            s.blit(linea, (r.x + 38, y))
            y += linea.get_height() + 6
        total = y + self.desplazamiento_mision - contenido.y
        self.desplazamiento_mision = max(0, min(self.desplazamiento_mision, total - contenido.h))
        s.set_clip(None)
        if total > contenido.h:
            if self.desplazamiento_mision < total - contenido.h:
                pygame.draw.rect(s, FONDO_PANEL, (r.x + 2, r.bottom - 26, r.w - 4, 24))
                pygame.draw.line(s, px.GRAFITO, (r.x + 2, r.bottom - 27), (r.right - 3, r.bottom - 27))
                flecha = px.letra(18).render("rueda para ver más", False, px.PLATA)
                fx = r.right - flecha.get_width() - 14
                s.blit(flecha, (fx, r.bottom - 22))
                pygame.draw.polygon(s, px.PLATA, [(fx - 16, r.bottom - 16), (fx - 6, r.bottom - 16), (fx - 11, r.bottom - 10)])

    def _consola(self, s: pygame.Surface) -> None:
        r = self.ZONA_CONSOLA
        px.marco(s, r, (10, 12, 20), px.GRIS)
        px.texto_con_sombra(s, "CONSOLA", px.letra(16, "titulo"), px.LIMA, (r.x + 14, r.y + 12))
        fuente = px.letra(22, "consola")
        lineas: list[tuple[str, tuple]] = []
        res = self.resultado
        if self.aviso and time.monotonic() - self.confirmar_reinicio < 3 and "Seguro" in self.aviso:
            lineas.append((self.aviso, px.AMARILLO))
        elif self.probando:
            lineas.append(("> pytest " + "." * (int(self.t * 4) % 4), px.AGUA))
        elif res and res.problema:
            lineas.append(("El código no arranca:", (255, 120, 130)))
            lineas += [(l, px.NARANJA) for l in _envolver(res.problema, fuente, r.w - 28)]
        elif res and res.primer_fallo and not (res.primer_fallo.oculta and not res.visibles_bien):
            p = res.primer_fallo
            lineas.append((f"FALLA: {nombre_visible(p.nombre)}", (255, 120, 130)))
            if p.donde:
                lineas.append((f"Se paró en {p.donde.split(':')[0]}", px.AMARILLO))
            for l in p.mensaje.splitlines():
                color = px.LIMA if l.startswith("esperaba") else (px.NARANJA if l.startswith("sale") else px.BLANCO)
                lineas += [(t, color) for t in _envolver(l, fuente, r.w - 28)]
        elif res and res.ocultas_bien:
            lineas.append(("OK: todo en verde. Sala limpia.", px.LIMA))
        elif self.aviso:
            lineas.append((self.aviso, px.PLATA))
        y = r.y + 32
        for texto, color in lineas:
            if y + 20 > r.bottom - 4:
                break
            s.blit(fuente.render(texto, False, color), (r.x + 14, y))
            y += 20


def _cortar(texto: str, fuente: pygame.font.Font, ancho: int) -> str:
    if fuente.size(texto)[0] <= ancho:
        return texto
    while texto and fuente.size(texto + "…")[0] > ancho:
        texto = texto[:-1]
    return texto + "…"


def _envolver_parrafos(texto: str, fuente: pygame.font.Font, ancho: int) -> list[str]:
    return [linea for bloque in texto.split("\n") for linea in _envolver(bloque, fuente, ancho)]


def _envolver(texto: str, fuente: pygame.font.Font, ancho: int) -> list[str]:
    lineas, actual = [], ""
    for palabra in texto.split(" "):
        prueba = f"{actual} {palabra}".strip()
        if fuente.size(prueba)[0] <= ancho or not actual:
            actual = prueba
        else:
            lineas.append(actual)
            actual = palabra
    if actual:
        lineas.append(actual)
    return lineas
