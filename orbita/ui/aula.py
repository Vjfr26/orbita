"""Una lección de la Academia: Luna explica, se prueba un ejemplo y luego llega el reto, con bichos pequeños.

Es la sala de combate de siempre con dos pestañas en el editor: el ejemplo, que se ejecuta con Ctrl+S y
enseña en la consola lo que escribe, y el reto, que se guarda con Ctrl+S y dispara como en cualquier sala.
"""
import threading
import time

import pygame

from .. import espacio, pruebas
from ..contenido import Leccion
from . import pixel as px
from .editor import Editor
from .sala import CONSOLA, EDITOR, ESCENA, MISION, Dialogo, Sala, _envolver
from .tema import ALTO

# En la lección el reto es corto y la consola cuenta más: lo que escribe el ejemplo
ZONA_MISION = pygame.Rect(MISION.x, MISION.y, MISION.w, 222)
ZONA_CONSOLA = pygame.Rect(CONSOLA.x, ZONA_MISION.bottom + 10, CONSOLA.w, CONSOLA.bottom - ZONA_MISION.bottom - 10)
ZONAS = {"escena": ESCENA, "mision": ZONA_MISION, "consola": ZONA_CONSOLA, "editor": EDITOR}


class Aula(Sala):
    ROTULO_MISION = "RETO"
    ZONA_MISION, ZONA_CONSOLA = ZONA_MISION, ZONA_CONSOLA

    def __init__(self, app, ticket, sector, leccion: Leccion) -> None:
        self.leccion = leccion
        super().__init__(app, ticket, sector)
        self.ejemplo = Editor(EDITOR.copy(), espacio.ejemplo(ticket))
        self.ejemplo.ayuda = "Ctrl+S: ejecutar"
        self.pestana = "reto"
        self.salida: pruebas.Salida | None = None
        self.ejecutando = False
        self.ejecutado = False
        self.paso: int | None = None
        abajo = ALTO - 50
        self.botones[1:2] = [px.BotonPixel("Explicación", pygame.Rect(16, abajo, 168, 40), self.explicar, px.AZUL, 20)]
        if not self.registro.get("leccion_vista"):
            self.explicar()

    # La explicación

    @property
    def pasos(self) -> list[tuple[str, str | None, str, str]]:
        """(texto, zona que se ilumina, a qué espera, pestaña): lo de Luna, el ejemplo y el reto."""
        explicacion = [(texto, zona, "seguir", "ejemplo") for texto, zona in self.leccion.pasos]
        ejemplo = ("Este es el ejemplo. Cámbialo si quieres y pulsa Ctrl+S para ejecutarlo: lo que escriba sale en la consola.",
                   None, "ejecutar", "ejemplo")
        reto = (self.leccion.reto, "mision", "seguir", "reto")
        return explicacion + [ejemplo, reto]

    def explicar(self) -> None:
        self.paso = 0
        self._mostrar_paso()

    def _mostrar_paso(self) -> None:
        texto, zona, espera, pestana = self.pasos[self.paso]
        self.pestana = pestana
        self.dialogo = Dialogo(texto, arriba=zona != "escena", espera=espera)

    def _siguiente_paso(self) -> None:
        if self.paso is None:
            return
        self.paso += 1
        if self.paso >= len(self.pasos):
            self._terminar_explicacion()
        else:
            self._mostrar_paso()

    def _terminar_explicacion(self) -> None:
        self.paso = None
        self.dialogo = None
        self.pestana = "reto"
        if not self.registro.get("leccion_vista"):
            self.registro["leccion_vista"] = True
            self.app.progreso.guardar()

    def _zona_guia(self) -> pygame.Rect | None:
        if self.paso is None or not self.dialogo:
            return None
        zona = self.pasos[self.paso][1]
        return ZONAS.get(zona) if zona else None

    # El ejemplo

    def _editor_activo(self) -> Editor:
        return self.ejemplo if self.pestana == "ejemplo" else self.editor

    def guardar(self) -> None:
        if self.pestana == "ejemplo":
            self.ejecutar_ejemplo()
        else:
            super().guardar()

    def ejecutar_ejemplo(self) -> None:
        if self.ejecutando:
            return
        self.ejemplo.guardar()
        self.ejecutando = True
        self.app.sonidos.sonar("carga")
        ruta, entrada = espacio.ejemplo(self.ticket), self.leccion.entrada

        def trabajo() -> None:
            try:
                salida = pruebas.ejecutar_programa(ruta, entrada)
            except Exception as e:
                salida = pruebas.Salida("", f"No se ha podido ejecutar: {e}")
            self.cola_hilos.put(("salida", salida))

        threading.Thread(target=trabajo, daemon=True).start()

    def _recibir(self, tipo: str, dato) -> None:
        if tipo != "salida":
            return super()._recibir(tipo, dato)
        self.ejecutando = False
        self.salida = dato
        self.ejemplo.marca = dato.linea - 1 if dato.linea else None
        self.app.sonidos.sonar("fallo" if dato.error else "prueba")
        if not dato.error:
            self.ejecutado = True
            if self.paso is not None and self.pasos[self.paso][2] == "ejecutar":
                self._siguiente_paso()

    def cambiar(self, pestana: str) -> None:
        if pestana != self.pestana:
            self.pestana = pestana
            self.app.sonidos.sonar("clic")

    def reiniciar(self) -> None:
        if self.pestana != "ejemplo":
            return super().reiniciar()
        espacio.reiniciar_ejemplo(self.ticket)
        self.ejemplo.cargar()
        self.ejemplo.marca = None
        self.salida = None
        self.aviso = "El ejemplo vuelve a estar como al principio."

    def salir(self) -> None:
        if self.ejemplo.sucio:
            self.ejemplo.guardar()
        super().salir()

    def _siguiente(self) -> tuple[str, object] | None:
        siguiente = self.app.siguiente_de(self.ticket)
        if siguiente:
            return "Siguiente lección", lambda: self.app.abrir_ticket(siguiente)
        primero = self.app.sectores[0].tickets[0]
        return "Al sector 1", lambda: self.app.abrir_ticket(primero)

    # Eventos

    def _pestanas(self) -> list[tuple[str, pygame.Rect, str]]:
        x, y = EDITOR.x + 10, EDITOR.y + 6
        nombre_reto = f"Reto · {self.ticket.archivo}"
        ancho_ejemplo = px.letra(20).size("Ejemplo")[0] + 24
        ancho_reto = px.letra(20).size(nombre_reto)[0] + 24
        return [("ejemplo", pygame.Rect(x, y, ancho_ejemplo, 22), "Ejemplo"),
                ("reto", pygame.Rect(x + ancho_ejemplo + 6, y, ancho_reto, 22), nombre_reto)]

    def evento(self, e: pygame.event.Event) -> None:
        if self.victoria:
            return super().evento(e)
        if self.paso is not None and self.dialogo:
            if e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE:
                self._terminar_explicacion()
                return
            if self.dialogo.espera == "seguir":
                avanzar = (e.type == pygame.KEYDOWN and e.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE)) or \
                          (e.type == pygame.MOUSEBUTTONDOWN and e.button == 1)
                if avanzar:
                    if not self.dialogo.completo:
                        self.dialogo.t = 99
                    else:
                        self._siguiente_paso()
                if e.type in (pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN, pygame.TEXTINPUT):
                    return
        if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
            for nombre, rect, _ in self._pestanas():
                if rect.collidepoint(e.pos):
                    if self.paso is None or self.pasos[self.paso][2] != "ejecutar":
                        self.cambiar(nombre)
                    return
        if e.type == pygame.KEYDOWN and e.key == pygame.K_TAB and e.mod & pygame.KMOD_CTRL:
            self.cambiar("reto" if self.pestana == "ejemplo" else "ejemplo")
            return
        super().evento(e)

    # Dibujo

    def _escena(self, s: pygame.Surface) -> None:
        self.combate.dibujar(s, ESCENA, bocadillo=not self.dialogo, probando=self.probando, resultado=self.resultado)
        numero = self.ticket.id.removeprefix("ACA-")
        bloque = self.app.academia.bloques[self.leccion.bloque - 1].upper()
        self.combate.dibujar_banner(s, ESCENA, f"ACADEMIA · LECCIÓN {numero} · {bloque}", self.ticket.titulo)

    def _sobre_el_editor(self, s: pygame.Surface) -> None:
        """Las dos pestañas, encima de la del propio editor."""
        r = EDITOR
        pygame.draw.rect(s, (14, 16, 30), (r.x + 4, r.y + 4, r.w // 2, 26))
        for nombre, rect, texto in self._pestanas():
            activa = nombre == self.pestana
            pygame.draw.rect(s, px.AZUL if activa else px.GRAFITO, rect)
            if activa:
                pygame.draw.line(s, px.CELESTE, rect.topleft, (rect.right - 1, rect.y), 2)
            editor = self.ejemplo if nombre == "ejemplo" else self.editor
            s.blit(px.letra(20).render(texto, False, px.BLANCO if activa else px.PLATA), (rect.x + 10, rect.y + 2))
            if editor.sucio:
                pygame.draw.rect(s, px.AMARILLO, (rect.right - 10, rect.y + 8, 5, 5))

    def _consola(self, s: pygame.Surface) -> None:
        if self.pestana != "ejemplo":
            return super()._consola(s)
        r = self.ZONA_CONSOLA
        px.marco(s, r, (10, 12, 20), px.GRIS)
        px.texto_con_sombra(s, "CONSOLA", px.letra(16, "titulo"), px.LIMA, (r.x + 14, r.y + 12))
        fuente = px.letra(22, "consola")
        lineas: list[tuple[str, tuple]] = []
        if self.aviso and "ejemplo" in self.aviso and self.salida is None:
            lineas.append((self.aviso, px.PLATA))
        if self.ejecutando:
            lineas.append(("> python ejemplo.py " + "." * (int(self.t * 4) % 4), px.AGUA))
        elif self.salida is None:
            lineas.append(("Pulsa Ctrl+S para ejecutar el ejemplo.", px.PLATA))
        else:
            lineas.append(("> python ejemplo.py", px.AGUA))
            for linea in self.salida.texto.splitlines() or ([] if self.salida.error else ["(no ha escrito nada)"]):
                lineas += [(t, px.BLANCO) for t in _envolver(linea, fuente, r.w - 28)]
            if self.salida.error:
                donde = f"Línea {self.salida.linea}: " if self.salida.linea else ""
                lineas += [(t, px.NARANJA) for t in _envolver(donde + self.salida.error, fuente, r.w - 28)]
        alto = (r.bottom - 8 - (r.y + 32)) // 20
        if len(lineas) > alto:   # como una terminal: lo último es lo que se ve
            lineas = lineas[:1] + lineas[-(alto - 1):]
        y = r.y + 32
        for texto, color in lineas:
            s.blit(fuente.render(texto, False, color), (r.x + 14, y))
            y += 20
