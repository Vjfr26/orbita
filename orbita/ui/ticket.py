import math
import queue
import shutil
import subprocess
import threading
import time
from pathlib import Path

import pygame

from .. import espacio, luna, practica, pruebas
from ..progreso import estrellas_de, rango
from .tema import (
    ALTO, AMBAR, ANCHO, CIAN, COLOR_TIPO, ELEVADA, FONDO, LINEA, MORADO, NOMBRE_TIPO, ROJO, SUPERFICIE, TENUE, TEXTO,
    VERDE, ajustar, brillo, caja, cortar, estrella, fuente, mezclar, parrafo, partir, rebote, suave,
)
from .widgets import Boton, etiqueta

VIGILAR_CADA = 0.4
ESPERA_TRAS_GUARDAR = 0.35
NUCLEO = (800, 250)


CODIGO = (125, 211, 252)


def _sin_relleno(lineas: list[str]) -> list[str]:
    """Las pruebas sin imports ni líneas en blanco de más, para que quepan."""
    limpias: list[str] = []
    for linea in lineas:
        if linea.startswith(("from ", "import ")) or (not linea.strip() and (not limpias or not limpias[-1].strip())):
            continue
        limpias.append(linea)
    return limpias


def _corto(ruta: Path) -> str:
    casa = str(Path.home())
    texto = str(ruta)
    return "~" + texto[len(casa):] if texto.startswith(casa) else texto


class Celebracion:
    def __init__(self, escena, recompensa, siguiente: tuple[str, object] | None) -> None:
        """siguiente: (texto del botón, acción) para seguir, o None."""
        self.escena, self.r, self.siguiente = escena, recompensa, siguiente
        self.t = 0.0
        self.sonadas = 0
        app = escena.app
        rect = pygame.Rect(0, 0, 620, 420)
        rect.center = (ANCHO // 2, ALTO // 2)
        self.rect = rect
        self.botones = []
        if siguiente:
            self.botones.append(Boton(siguiente[0], pygame.Rect(rect.x + 40, rect.bottom - 76, 220, 46), siguiente[1], "primario"))
        self.botones.append(Boton("Seguir mejorando" if recompensa.estrellas < 3 else "Quedarme aquí",
                                  pygame.Rect(rect.centerx - 90 if not siguiente else rect.x + 276, rect.bottom - 76, 180, 46), self.cerrar))
        self.botones.append(Boton("Práctica" if escena.sesion else "Estación", pygame.Rect(rect.right - 160, rect.bottom - 76, 120, 46), escena.volver))

    def cerrar(self) -> None:
        self.escena.celebracion = None

    def evento(self, e) -> None:
        if self.t > 1.6:
            for b in self.botones:
                if b.evento(e, self.escena.app.sonidos):
                    return
        if e.type == pygame.KEYDOWN and e.key == pygame.K_RETURN and self.siguiente and self.t > 1.6:
            self.siguiente[1]()

    def dibujar(self, s: pygame.Surface, dt: float) -> None:
        app = self.escena.app
        self.t += dt
        velo = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
        velo.fill((4, 7, 14, int(170 * suave(self.t / 0.3))))
        s.blit(velo, (0, 0))
        escala = rebote(min(1.0, self.t / 0.45))
        rect = self.rect.copy()
        rect.h = int(self.rect.h * max(0.05, escala))
        rect.center = self.rect.center
        completo = self.r.estrellas >= 2
        color = VERDE if completo else AMBAR
        brillo(s, rect.center, 360, color, 0.55)
        caja(s, rect, SUPERFICIE, color, 20, 2)
        if self.t < 0.4:
            return
        titulo = "SISTEMA REPARADO" if completo else "FUNCIONA… A MEDIAS"
        img = fuente(34, True).render(titulo, True, color)
        s.blit(img, img.get_rect(center=(rect.centerx, rect.y + 56)))
        sub = "Pasan las pruebas visibles y las ocultas." if completo else "Pasan tus pruebas, pero fallan casos que no estaban a la vista."
        if self.escena.ticket.es_de_pruebas:
            sub = "Tus pruebas pillan todas las versiones rotas." if completo else "Tus pruebas pasan, pero alguna versión rota se escapa."
        img = fuente(15).render(sub, True, TENUE)
        s.blit(img, img.get_rect(center=(rect.centerx, rect.y + 94)))
        for k in range(3):
            momento = 0.55 + k * 0.38
            x = rect.centerx - 150 + k * 150
            y = rect.y + 168
            if k < self.r.estrellas and self.t >= momento:
                if self.sonadas <= k:
                    self.sonadas = k + 1
                    app.sonidos.sonar("estrella")
                    app.particulas.estallido(x, y, AMBAR, 26, 220)
                tam = 38 * rebote(min(1.0, (self.t - momento) / 0.35))
                brillo(s, (x, y), 70, AMBAR, 0.9)
                estrella(s, (x, y), tam, AMBAR)
            else:
                estrella(s, (x, y), 38, LINEA, False)
        motivos = ["Pruebas visibles", "Pruebas ocultas" if not self.escena.ticket.es_de_pruebas else "Mutantes atrapados", f"En menos de {self.escena.ticket.minutos} min"]
        for k, motivo in enumerate(motivos):
            img = fuente(12).render(motivo, True, TEXTO if k < self.r.estrellas else TENUE)
            s.blit(img, img.get_rect(center=(rect.centerx - 150 + k * 150, rect.y + 222)))
        if self.t > 1.5:
            mostrada = int(self.r.xp * suave((self.t - 1.5) / 0.8))
            texto = f"+{mostrada} XP" if self.r.xp else "Sin XP nueva: ya tenías estas estrellas"
            img = fuente(28 if self.r.xp else 16, True).render(texto, True, CIAN if self.r.xp else TENUE)
            s.blit(img, img.get_rect(center=(rect.centerx, rect.y + 270)))
            if self.r.rango_nuevo:
                img = fuente(18, True).render(f"Nuevo rango: {self.r.rango_nuevo}", True, MORADO)
                s.blit(img, img.get_rect(center=(rect.centerx, rect.y + 306)))
        if self.t > 1.6:
            for b in self.botones:
                b.dibujar(s)


class PantallaTicket:
    def __init__(self, app, ticket, sector, sesion: practica.Sesion | None = None) -> None:
        self.app, self.ticket, self.sector, self.sesion = app, ticket, sector, sesion
        self.volver = app.ir_a_practica if sesion else app.ir_a_estacion
        self.carpeta = espacio.preparar(ticket)
        datos = app.progreso.registro(ticket)
        if "inicio" not in datos:
            datos["inicio"] = time.time()
            app.progreso.guardar()
        self.t = 0.0
        self.resultado: pruebas.Resultado | None = None
        self.mostrado_desde = 0.0
        self.probando = False
        self.cola: queue.Queue = queue.Queue()
        self.huella = espacio.huella(ticket)
        self.cambio_en: float | None = None
        self.mirado_en = 0.0
        self.ejecuciones = 0
        self.mejor = app.progreso.estrellas(ticket)
        self.celebracion: Celebracion | None = None
        self.pista: str | None = None
        self.pensando = False
        self.confirmar_reinicio = 0.0
        self.temblor = 0.0
        self.aviso = ""
        y = ALTO - 76
        self.botones = [
            Boton("Abrir en VS Code", pygame.Rect(24, y, 176, 46), self.abrir_editor, "primario"),
            Boton("Probar ahora", pygame.Rect(212, y, 122, 46), self.probar),
            Boton("Pista de Luna", pygame.Rect(346, y, 134, 46), self.pedir_pista),
            Boton("Empezar de cero", pygame.Rect(492, y, 132, 46), self.reiniciar, "peligro", 13),
            Boton("‹ Práctica" if sesion else "‹ Estación", pygame.Rect(24, 12, 120, 40), self.volver, "secundario", 14),
        ]
        self.probar(contar=False)

    def salir(self) -> None:
        pass

    # Acciones

    def abrir_editor(self) -> None:
        code = shutil.which("code")
        if not code:
            self.aviso = "No encuentro VS Code. Abre a mano la carpeta: " + _corto(self.carpeta)
            return
        subprocess.Popen([code, str(self.carpeta), str(espacio.editable(self.ticket))], start_new_session=True,
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        self.aviso = "Abierto en VS Code. Guarda el archivo y Órbita lo prueba."

    def probar(self, contar: bool = True) -> None:
        if self.probando:
            return
        self.probando = True
        self.ejecuciones += 1 if contar else 0

        def trabajo() -> None:
            try:
                r = pruebas.ejecutar(self.ticket, self.carpeta)
            except Exception as e:
                r = pruebas.Resultado(problema=f"No se pudieron ejecutar las pruebas: {e}")
            self.cola.put(("resultado", r))

        threading.Thread(target=trabajo, daemon=True).start()

    def pedir_pista(self) -> None:
        if self.pensando:
            return
        self.pensando = True
        self.pista = ""
        codigo = espacio.leer_codigo(self.ticket)
        resultado = self.resultado

        def trabajo() -> None:
            self.cola.put(("pista", luna.pedir_pista(self.ticket, codigo, resultado)))

        threading.Thread(target=trabajo, daemon=True).start()

    def reiniciar(self) -> None:
        if time.monotonic() - self.confirmar_reinicio > 3:
            self.confirmar_reinicio = time.monotonic()
            self.aviso = "¿Seguro? Se pierde lo que has escrito. Pulsa otra vez para empezar de cero."
            return
        espacio.reiniciar(self.ticket)
        self.app.progreso.registro(self.ticket)["inicio"] = time.time()
        self.app.progreso.guardar()
        self.ejecuciones = 0
        self.aviso = "Empiezas de cero. El reloj también."

    # Bucle

    def segundos(self) -> float:
        return time.time() - self.app.progreso.registro(self.ticket)["inicio"]

    def evento(self, e: pygame.event.Event) -> None:
        if self.celebracion:
            self.celebracion.evento(e)
            return
        if e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE:
            if self.pista is not None and not self.pensando:
                self.pista = None
            else:
                self.volver()
            return
        if self.pista is not None and e.type == pygame.MOUSEBUTTONDOWN and self._cerrar_pista().collidepoint(e.pos):
            self.pista = None
            return
        for b in self.botones:
            if b.evento(e, self.app.sonidos):
                return

    def actualizar(self, dt: float) -> None:
        self.t += dt
        self.temblor = max(0.0, self.temblor - dt)
        if self.t - self.mirado_en > VIGILAR_CADA:
            self.mirado_en = self.t
            huella = espacio.huella(self.ticket)
            if huella != self.huella:
                self.huella = huella
                self.cambio_en = self.t
                self.app.sonidos.sonar("guardado")
        if self.cambio_en is not None and self.t - self.cambio_en > ESPERA_TRAS_GUARDAR and not self.probando:
            self.cambio_en = None
            self.probar()
        while not self.cola.empty():
            tipo, dato = self.cola.get()
            if tipo == "pista":
                self.pista, self.pensando = dato, False
            else:
                self._llego(dato)

    def _llego(self, r: pruebas.Resultado) -> None:
        self.probando = False
        self.resultado = r
        self.mostrado_desde = self.t
        estrellas = estrellas_de(r, self.segundos(), self.ticket.minutos)
        if espacio.leer_codigo(self.ticket) == self.ticket.leer("inicial.py"):
            estrellas = 0
        if estrellas == 0:
            self.app.sonidos.sonar("fallo")
            self.temblor = 0.4
            return
        if estrellas > self.mejor:
            if self.sesion:
                recompensa = self.app.progreso.completar_practica(self.sesion, estrellas, self.segundos(), self.ejecuciones)
            else:
                recompensa = self.app.progreso.completar(self.ticket, estrellas, self.segundos(), self.ejecuciones, self.sector)
            self.mejor = max(self.mejor, estrellas)
            self.app.sonidos.sonar("reparado")
            self.app.particulas.estallido(*NUCLEO, VERDE if estrellas >= 2 else AMBAR, 70, 340)
            if recompensa.rango_nuevo:
                self.app.sonidos.sonar("rango")
            for logro in recompensa.logros:
                self.app.toasts.mostrar("Logro", logro, MORADO)
            self.celebracion = Celebracion(self, recompensa, self._siguiente())
        else:
            self.app.sonidos.sonar("prueba")

    def _siguiente(self) -> tuple[str, object] | None:
        if self.sesion and self.sesion.modo == "generado":
            tema = self.sesion.tema
            return "Otro de este tema", lambda: self.app.abrir_sesion(practica.nuevo_ejercicio(tema))
        if self.sesion:
            return None
        siguiente = self.app.siguiente_de(self.ticket)
        return ("Siguiente ticket", lambda: self.app.abrir_ticket(siguiente)) if siguiente else None

    # Dibujo

    def dibujar(self, s: pygame.Surface, dt: float) -> None:
        self._cabecera(s)
        self._ficha(s)
        self._sistema(s)
        for b in self.botones:
            b.dibujar(s)
        if self.aviso:
            img = fuente(13).render(self.aviso, True, AMBAR if "Seguro" in self.aviso else TENUE)
            s.blit(img, (40, ALTO - 100))
        if self.pista is not None:
            self._pista(s)
        if self.celebracion:
            self.celebracion.dibujar(s, dt)

    def _cabecera(self, s: pygame.Surface) -> None:
        pygame.draw.rect(s, SUPERFICIE, (0, 0, ANCHO, 64))
        pygame.draw.line(s, LINEA, (0, 64), (ANCHO, 64))
        color = COLOR_TIPO.get(self.ticket.tipo, CIAN)
        s.blit(fuente(15, True, True).render(self.ticket.id, True, TEXTO), (168, 22))
        x = 168 + fuente(15, True, True).size(self.ticket.id)[0] + 14
        x = etiqueta(s, NOMBRE_TIPO.get(self.ticket.tipo, self.ticket.tipo.upper()), x, 20, color).right + 8
        if self.sesion:
            etiqueta(s, practica.NOMBRE_MODO[self.sesion.modo] + " · " + self.sesion.tema, x, 20, CIAN)
        else:
            etiqueta(s, f"prioridad {self.ticket.prioridad}", x, 20, ROJO if self.ticket.prioridad in ("alta", "crítica") else TENUE)
        segundos = self.segundos()
        objetivo = self.ticket.minutos * 60
        color_reloj = VERDE if segundos <= objetivo * 0.7 else (AMBAR if segundos <= objetivo else ROJO)
        reloj = f"{int(segundos // 60):02d}:{int(segundos % 60):02d}"
        img = fuente(24, True, True).render(reloj, True, color_reloj)
        s.blit(img, (ANCHO - 40 - img.get_width(), 8))
        img = fuente(12).render(f"objetivo {self.ticket.minutos} min", True, TENUE)
        s.blit(img, (ANCHO - 40 - img.get_width(), 40))
        for k in range(3):
            estrella(s, (ANCHO - 230 + k * 24, 32), 9, AMBAR if k < self.mejor else LINEA, k < self.mejor)

    def _ficha(self, s: pygame.Surface) -> None:
        tarjeta = pygame.Rect(24, 84, 600, ALTO - 210)
        caja(s, tarjeta, SUPERFICIE, LINEA, 16)
        x, y, ancho = tarjeta.x + 24, tarjeta.y + 22, tarjeta.w - 48
        for linea in partir(self.ticket.titulo, fuente(24, True), ancho):
            s.blit(fuente(24, True).render(linea, True, TEXTO), (x, y))
            y += 32
        y += 8
        texto = parrafo(self.ticket.descripcion, 15, ancho, (205, 214, 232), CODIGO, 22)
        s.blit(texto, (x, y))
        y += texto.get_height()
        y += 14
        s.blit(fuente(12, True).render("CRITERIOS DE ACEPTACIÓN", True, CIAN), (x, y))
        y += 26
        cumplido = bool(self.resultado and self.resultado.pruebas and all(p.bien for p in self.resultado.pruebas))
        for criterio in self.ticket.criterios:
            texto = parrafo(criterio, 14, ancho - 26, TEXTO, CODIGO, 20)
            if cumplido:
                pygame.draw.rect(s, VERDE, (x, y + 3, 14, 14), border_radius=4)
                pygame.draw.lines(s, FONDO, False, [(x + 3, y + 10), (x + 6, y + 13), (x + 11, y + 6)], 2)
            else:
                pygame.draw.rect(s, LINEA, (x, y + 3, 14, 14), 2, border_radius=4)
            s.blit(texto, (x + 26, y))
            y += texto.get_height()
            y += 6
        y += 10
        cx = x
        for concepto in self.ticket.conceptos:
            cx = etiqueta(s, concepto, cx, y, MORADO, 12).right + 6
        y += 34
        s.blit(fuente(12, True).render("ARCHIVO", True, TENUE), (x, y))
        ruta = ajustar(_corto(espacio.editable(self.ticket)), fuente(13, False, True), ancho)
        s.blit(fuente(13, False, True).render(ruta, True, TEXTO), (x, y + 18))
        y += 50
        limite = tarjeta.bottom - 18
        self.fin_del_texto, self.fin_de_la_ficha = y, limite
        if y + 60 < limite:
            titulo = "TUS PRUEBAS, TAL COMO VAN" if self.ticket.es_de_pruebas else "PRUEBAS QUE TIENE QUE PASAR"
            s.blit(fuente(12, True).render(titulo, True, TENUE), (x, y))
            y += 22
            codigo = espacio.leer_codigo(self.ticket) if self.ticket.es_de_pruebas else self.ticket.leer("test_visibles.py")
            area = pygame.Rect(x, y, ancho, limite - y)
            pygame.draw.rect(s, (9, 14, 25), area, border_radius=10)
            yy = area.y + 10
            lineas = _sin_relleno(codigo.rstrip().splitlines())
            caben = max(1, (area.h - 16) // 17)
            if len(lineas) > caben:
                lineas = lineas[:caben - 1] + ["…"]
            for linea in lineas:
                color = MORADO if linea.startswith(("def ", "from ", "import ")) else ((120, 200, 255) if "assert" in linea else (190, 200, 220))
                s.blit(fuente(12, False, True).render(cortar(linea, fuente(12, False, True), area.w - 28) or " ", True, color), (area.x + 14, yy))
                yy += 17

    def _luces(self) -> list[tuple[pruebas.Prueba | None, bool]]:
        if not self.resultado:
            return []
        return [(p, p.oculta) for p in self.resultado.pruebas]

    def _sistema(self, s: pygame.Surface) -> None:
        panel = pygame.Rect(648, 84, ANCHO - 672, ALTO - 110)
        dx = int(math.sin(self.temblor * 60) * 8 * self.temblor)
        panel.x += dx
        caja(s, panel, SUPERFICIE, LINEA, 16)
        s.blit(fuente(12, True).render("SISTEMA", True, CIAN), (panel.x + 24, panel.y + 18))
        cx, cy = NUCLEO[0] + dx, NUCLEO[1]
        luces = self._luces()
        tapadas = not (self.resultado and self.resultado.visibles_bien)
        contadas = [(p, o) for p, o in luces if not (o and tapadas)]
        bien = sum(1 for p, _ in contadas if p.bien)
        todo = bool(luces) and not tapadas and bien == len(contadas)
        color_nucleo = VERDE if todo else (ROJO if self.resultado and (self.resultado.problema or bien < len(contadas)) else CIAN)
        brillo(s, (cx, cy), 150, color_nucleo, 0.55 + 0.2 * math.sin(self.t * (6 if self.probando else 2)))
        pygame.draw.circle(s, ELEVADA, (cx, cy), 92)
        n = max(1, len(luces))
        for i, (p, oculta) in enumerate(luces):
            aparece = self.t - self.mostrado_desde - i * 0.06
            if aparece < 0 or (oculta and tapadas):
                color = LINEA
            elif p.bien:
                color = VERDE
            else:
                color = ROJO if int((self.t - self.mostrado_desde) * 4) % 2 or aparece > 0.8 else mezclar(ROJO, FONDO, 0.5)
            inicio = math.pi / 2 - (i + 1) * math.tau / n + 0.04
            pygame.draw.arc(s, color, (cx - 110, cy - 110, 220, 220), inicio, inicio + math.tau / n - 0.08, 12)
        if self.probando:
            angulo = self.t * 5
            pygame.draw.arc(s, CIAN, (cx - 126, cy - 126, 252, 252), angulo, angulo + 1.2, 3)
        pygame.draw.circle(s, mezclar(color_nucleo, ELEVADA, 0.3), (cx, cy), 92, 2)
        if self.probando:
            centro = "probando…"
        elif self.resultado and self.resultado.problema:
            centro = "no arranca"
        elif luces:
            centro = f"{bien}/{len(contadas)}"
        else:
            centro = "—"
        img = fuente(30 if luces and not self.probando and not (self.resultado and self.resultado.problema) else 18, True).render(centro, True, TEXTO)
        s.blit(img, img.get_rect(center=(cx, cy - 6)))
        sub = "pruebas en verde" if luces and not self.probando and not self.resultado.problema else ""
        if sub:
            img = fuente(12).render(sub, True, TENUE)
            s.blit(img, img.get_rect(center=(cx, cy + 22)))

        x = panel.x + 300
        y = panel.y + 52
        vigilando = fuente(13).render(f"Vigilando {espacio.editable(self.ticket).name}: guarda y lo pruebo", True, TENUE)
        pygame.draw.circle(s, VERDE if int(self.t * 2) % 2 else mezclar(VERDE, FONDO, 0.5), (x + 4, y + 9), 4)
        s.blit(vigilando, (x + 16, y))
        y += 34
        for titulo, grupo in (("Visibles", False), ("Ocultas" if not self.ticket.es_de_pruebas else "Mutantes", True)):
            de_grupo = [p for p, oculta in luces if oculta == grupo]
            s.blit(fuente(12, True).render(titulo.upper(), True, TENUE), (x, y))
            y += 22
            if grupo and de_grupo and tapadas:
                cuantas = f"{len(de_grupo)} {'ocultas' if not self.ticket.es_de_pruebas else 'versiones rotas'}"
                s.blit(fuente(13).render(f"{cuantas}: se ven cuando pasen las visibles", True, TENUE), (x, y))
                y += 34
                continue
            if not de_grupo:
                texto = "Se ven cuando pasen las visibles" if grupo else "Aún sin probar"
                s.blit(fuente(13).render(texto, True, TENUE), (x, y))
                y += 24
            cabe = 5 if grupo or len(luces) <= 9 else 4
            for p in de_grupo[:cabe]:
                color = VERDE if p.bien else ROJO
                pygame.draw.circle(s, color, (x + 6, y + 9), 5)
                nombre = cortar(p.nombre.removeprefix("mutante: ").removeprefix("test_").replace("_", " "), fuente(13), panel.right - x - 40)
                s.blit(fuente(13).render(nombre, True, TEXTO if p.bien else (255, 200, 200)), (x + 20, y))
                y += 20
            if len(de_grupo) > cabe:
                resto = de_grupo[cabe:]
                mal = sum(1 for p in resto if not p.bien)
                texto = f"y {len(resto)} más" + (f" ({mal} fallan)" if mal else ", todas en verde")
                s.blit(fuente(13).render(texto, True, ROJO if mal else TENUE), (x + 20, y))
                y += 20
            y += 10

        caja_fallo = pygame.Rect(panel.x + 20, panel.y + 360, panel.w - 40, panel.h - 380)
        if self.resultado and (self.resultado.problema or self.resultado.primer_fallo):
            caja(s, caja_fallo, (24, 14, 20), ROJO, 12)
            pygame.draw.rect(s, ROJO, (caja_fallo.x, caja_fallo.y + 12, 4, caja_fallo.h - 24), border_radius=2)
            if self.resultado.problema:
                titulo, cuerpo = "No arranca", self.resultado.problema
            else:
                f = self.resultado.primer_fallo
                titulo = ("Prueba oculta: " if f.oculta else "Falla: ") + f.nombre
                cuerpo = f.mensaje or "Falla sin mensaje: mira la salida de pytest."
            s.blit(fuente(14, True).render(cortar(titulo, fuente(14, True), caja_fallo.w - 36), True, ROJO), (caja_fallo.x + 18, caja_fallo.y + 14))
            yy = caja_fallo.y + 42
            donde = "" if self.resultado.problema else self.resultado.primer_fallo.donde
            if donde:
                lugar, _, codigo = donde.partition(": ")
                s.blit(fuente(13, True).render("Se paró en " + lugar, True, AMBAR), (caja_fallo.x + 18, yy))
                s.blit(fuente(13, False, True).render(cortar(codigo, fuente(13, False, True), caja_fallo.w - 36), True, TEXTO), (caja_fallo.x + 18, yy + 18))
                yy += 48
            lineas = [ln for parte in cuerpo.split("\n") for ln in partir(parte, fuente(13, False, True), caja_fallo.w - 36)]
            for linea in lineas[:max(1, (caja_fallo.bottom - 16 - yy) // 19)]:
                color = (255, 214, 214)
                if linea.startswith("esperaba:"):
                    color = VERDE
                elif linea.startswith("sale:"):
                    color = AMBAR
                s.blit(fuente(13, False, True).render(linea, True, color), (caja_fallo.x + 18, yy))
                yy += 19
        elif self.resultado and self.mejor:
            caja(s, caja_fallo, (12, 26, 22), VERDE, 12)
            texto = "Todo en verde. Si quieres la tercera estrella, prueba a hacerlo en menos tiempo con «Empezar de cero»." if self.mejor < 3 else "Reparado con tres estrellas. Puedes pulir el código: las pruebas te avisan si rompes algo."
            yy = caja_fallo.y + 18
            for linea in partir(texto, fuente(15), caja_fallo.w - 36):
                s.blit(fuente(15).render(linea, True, TEXTO), (caja_fallo.x + 18, yy))
                yy += 22
            yy += 14
            minutos, segundos = divmod(int(self.segundos()), 60)
            datos = [("Tiempo", f"{minutos:02d}:{segundos:02d}", VERDE if self.segundos() <= self.ticket.minutos * 60 else AMBAR),
                     ("Objetivo", f"{self.ticket.minutos} min", TENUE),
                     ("Pruebas", f"{len(self.resultado.pruebas)}/{len(self.resultado.pruebas)}", VERDE),
                     ("Ejecuciones", str(max(1, self.ejecuciones)), TEXTO)]
            ancho = (caja_fallo.w - 36) // len(datos)
            for i, (nombre, valor, color) in enumerate(datos):
                dx = caja_fallo.x + 18 + i * ancho
                s.blit(fuente(12, True).render(nombre.upper(), True, TENUE), (dx, yy))
                s.blit(fuente(22, True, True).render(valor, True, color), (dx, yy + 18))
        else:
            caja(s, caja_fallo, ELEVADA, LINEA, 12)
            texto = self.ticket.pista_inicial or "Abre el ticket en VS Code, haz el cambio y guarda: aquí verás qué pruebas pasan."
            yy = caja_fallo.y + 18
            for linea in partir(texto, fuente(15), caja_fallo.w - 36):
                s.blit(fuente(15).render(linea, True, TENUE), (caja_fallo.x + 18, yy))
                yy += 22

    def _cerrar_pista(self) -> pygame.Rect:
        return pygame.Rect(ANCHO - 76, ALTO - 300, 32, 32)

    def _pista(self, s: pygame.Surface) -> None:
        rect = pygame.Rect(ANCHO - 520, ALTO - 310, 480, 220)
        brillo(s, rect.center, 260, MORADO, 0.5)
        caja(s, rect, ELEVADA, MORADO, 16, 2)
        avatar = self.app.avatar_luna
        if avatar:
            s.blit(avatar, (rect.x + 18, rect.y + 18))
        s.blit(fuente(15, True).render("Luna", True, MORADO), (rect.x + 86, rect.y + 22))
        s.blit(fuente(12).render("pista, no solución", True, TENUE), (rect.x + 86, rect.y + 42))
        cerrar = self._cerrar_pista()
        s.blit(fuente(18, True).render("×", True, TENUE), fuente(18, True).render("×", True, TENUE).get_rect(center=cerrar.center))
        texto = "Pensando" + "." * (1 + int(self.t * 3) % 3) if self.pensando else self.pista
        y = rect.y + 84
        for linea in partir(texto or "", fuente(15), rect.w - 40)[:6]:
            s.blit(fuente(15).render(linea, True, TEXTO), (rect.x + 20, y))
            y += 21
