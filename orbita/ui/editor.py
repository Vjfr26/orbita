"""Editor de código dentro del juego: colores de Python, deshacer, copiar y pegar, sangría y Ctrl+S."""
import builtins
import keyword
import re
import time
from pathlib import Path

import pygame

from . import pixel as px

FONDO = (16, 18, 32)
LINEA_ACTUAL = (26, 30, 52)
SELECCION = (48, 76, 140)
NUMEROS = (86, 108, 134)
TEXTO = (222, 228, 242)
COLORES = {
    "clave": (255, 140, 110),
    "nombre": px.AGUA,
    "propio": px.CELESTE,
    "cadena": px.LIMA,
    "numero": px.AMARILLO,
    "comentario": (124, 142, 168),
    "especial": (200, 160, 255),
}
CLAVES = set(keyword.kwlist) - {"True", "False", "None"}
PROPIOS = {n for n in dir(builtins) if not n.startswith("_")}
TOKEN = re.compile(
    r"(?P<comentario>#.*)"
    r"|(?P<cadena>[rbfuRBFU]{0,2}(\"[^\"\\]*(?:\\.[^\"\\]*)*\"?|'[^'\\]*(?:\\.[^'\\]*)*'?))"
    r"|(?P<numero>\b\d[\d_]*(?:\.\d+)?(?:e[+-]?\d+)?\b)"
    r"|(?P<palabra>[^\W\d]\w*)"
    r"|(?P<deco>@[\w.]+)"
)
TRIPLE = re.compile(r'[rbfuRBFU]{0,2}("""|\'\'\')')


def colorear(linea: str, abierta: str | None) -> tuple[list[tuple[str, tuple]], str | None]:
    """Trozos (texto, color) de una línea. abierta es la comilla triple que viene de líneas anteriores."""
    trozos: list[tuple[str, tuple]] = []
    i = 0
    if abierta:
        fin = linea.find(abierta)
        if fin < 0:
            return [(linea, COLORES["cadena"])], abierta
        trozos.append((linea[:fin + 3], COLORES["cadena"]))
        i = fin + 3
    anterior = ""
    while i < len(linea):
        triple = TRIPLE.search(linea, i)
        hasta = triple.start() if triple else len(linea)
        for m in TOKEN.finditer(linea, i, hasta):
            if m.start() > i:
                trozos.append((linea[i:m.start()], TEXTO))
            tipo = m.lastgroup
            texto = m.group()
            if tipo == "palabra":
                if anterior in ("def", "class"):
                    color = COLORES["nombre"]
                elif texto in CLAVES:
                    color = COLORES["clave"]
                elif texto in ("True", "False", "None", "self"):
                    color = COLORES["especial"]
                elif texto in PROPIOS:
                    color = COLORES["propio"]
                else:
                    color = TEXTO
                anterior = texto
            elif tipo == "deco":
                color = COLORES["especial"]
            else:
                color = COLORES[tipo]
            trozos.append((texto, color))
            i = m.end()
            if tipo == "comentario":
                return trozos, None
        if i < hasta:
            trozos.append((linea[i:hasta], TEXTO))
            i = hasta
        if triple:
            delim = triple.group(1)
            cierre = linea.find(delim, triple.end())
            if cierre < 0:
                trozos.append((linea[triple.start():], COLORES["cadena"]))
                return trozos, delim
            trozos.append((linea[triple.start():cierre + 3], COLORES["cadena"]))
            i = cierre + 3
    return trozos, None


class Editor:
    def __init__(self, rect: pygame.Rect, ruta: Path) -> None:
        self.rect = rect
        self.ruta = ruta
        self.fuente = pygame.font.SysFont("dejavusansmono,ubuntumono,notosansmono,monospace", 15)
        self.alto = 21
        self.ancho = self.fuente.size("M")[0]
        self.lineas: list[str] = [""]
        self.fila = self.col = 0
        self.ancla: tuple[int, int] | None = None
        self.arriba = 0
        self.izquierda = 0
        self.deshacer: list[tuple] = []
        self.rehacer: list[tuple] = []
        self.ultimo_tecleo = 0.0
        self.sucio = False
        self.foco = True
        self.marca: int | None = None
        self.t = 0.0
        self.arrastrando = False
        self.ultimo_clic = (0.0, (0, 0))
        self.ayuda = "Ctrl+S: guardar y disparar"
        self.cargar()

    # Archivo

    def cargar(self) -> None:
        try:
            texto = self.ruta.read_text(encoding="utf-8")
        except OSError:
            texto = ""
        self.lineas = texto.replace("\r\n", "\n").replace("\t", "    ").split("\n")
        if len(self.lineas) > 1 and self.lineas[-1] == "":
            self.lineas.pop()
        self.fila = min(self.fila, len(self.lineas) - 1)
        self.col = min(self.col, len(self.lineas[self.fila]))
        self.ancla = None
        self.sucio = False

    @property
    def texto(self) -> str:
        return "\n".join(self.lineas) + "\n"

    def guardar(self) -> bool:
        """Escribe el archivo; devuelve True si había algo que escribir."""
        texto = self.texto
        try:
            actual = self.ruta.read_text(encoding="utf-8")
        except OSError:
            actual = None
        if actual != texto:
            self.ruta.write_text(texto, encoding="utf-8")
        cambiado = self.sucio or actual != texto
        self.sucio = False
        return cambiado

    # Edición

    def _foto(self) -> tuple:
        return (list(self.lineas), self.fila, self.col)

    def _antes_de_cambiar(self, agrupar: bool = False) -> None:
        ahora = time.monotonic()
        if not (agrupar and ahora - self.ultimo_tecleo < 1.0 and self.deshacer):
            self.deshacer.append(self._foto())
            del self.deshacer[:-300]
        self.ultimo_tecleo = ahora if agrupar else 0.0
        self.rehacer.clear()
        self.sucio = True

    def _seleccion(self) -> tuple[tuple[int, int], tuple[int, int]] | None:
        if self.ancla is None or self.ancla == (self.fila, self.col):
            return None
        return tuple(sorted([self.ancla, (self.fila, self.col)]))  # type: ignore[return-value]

    def texto_seleccionado(self) -> str:
        sel = self._seleccion()
        if not sel:
            return ""
        (f1, c1), (f2, c2) = sel
        if f1 == f2:
            return self.lineas[f1][c1:c2]
        partes = [self.lineas[f1][c1:]] + self.lineas[f1 + 1:f2] + [self.lineas[f2][:c2]]
        return "\n".join(partes)

    def _borrar_seleccion(self) -> bool:
        sel = self._seleccion()
        if not sel:
            self.ancla = None
            return False
        (f1, c1), (f2, c2) = sel
        self.lineas[f1:f2 + 1] = [self.lineas[f1][:c1] + self.lineas[f2][c2:]]
        self.fila, self.col = f1, c1
        self.ancla = None
        return True

    def insertar(self, texto: str, agrupar: bool = False) -> None:
        self._antes_de_cambiar(agrupar and "\n" not in texto)
        self._borrar_seleccion()
        texto = texto.replace("\r\n", "\n").replace("\t", "    ")
        linea = self.lineas[self.fila]
        antes, despues = linea[:self.col], linea[self.col:]
        partes = texto.split("\n")
        if len(partes) == 1:
            self.lineas[self.fila] = antes + texto + despues
            self.col += len(texto)
        else:
            nuevas = [antes + partes[0]] + partes[1:-1] + [partes[-1] + despues]
            self.lineas[self.fila:self.fila + 1] = nuevas
            self.fila += len(partes) - 1
            self.col = len(partes[-1])
        self._a_la_vista()

    def nueva_linea(self) -> None:
        self._antes_de_cambiar()
        self._borrar_seleccion()
        linea = self.lineas[self.fila]
        antes, despues = linea[:self.col], linea[self.col:]
        sangria = len(antes) - len(antes.lstrip(" "))
        if antes.rstrip().endswith(":"):
            sangria += 4
        self.lineas[self.fila] = antes.rstrip() if not antes.strip() else antes
        self.lineas.insert(self.fila + 1, " " * sangria + despues.lstrip(" "))
        self.fila += 1
        self.col = sangria
        self._a_la_vista()

    def borrar_atras(self) -> None:
        if self._seleccion():
            self._antes_de_cambiar()
            self._borrar_seleccion()
            return
        if self.col == 0 and self.fila == 0:
            return
        self._antes_de_cambiar(agrupar=True)
        linea = self.lineas[self.fila]
        if self.col == 0:
            anterior = self.lineas[self.fila - 1]
            self.lineas[self.fila - 1:self.fila + 1] = [anterior + linea]
            self.fila -= 1
            self.col = len(anterior)
        else:
            antes = linea[:self.col]
            cuantos = 1
            if antes and not antes.strip(" "):
                cuantos = (len(antes) - 1) % 4 + 1
            self.lineas[self.fila] = linea[:self.col - cuantos] + linea[self.col:]
            self.col -= cuantos
        self._a_la_vista()

    def borrar_delante(self) -> None:
        if self._seleccion():
            self._antes_de_cambiar()
            self._borrar_seleccion()
            return
        linea = self.lineas[self.fila]
        if self.col == len(linea) and self.fila == len(self.lineas) - 1:
            return
        self._antes_de_cambiar(agrupar=True)
        if self.col == len(linea):
            self.lineas[self.fila:self.fila + 2] = [linea + self.lineas[self.fila + 1]]
        else:
            self.lineas[self.fila] = linea[:self.col] + linea[self.col + 1:]

    def sangrar(self, menos: bool = False) -> None:
        sel = self._seleccion()
        if not sel and not menos:
            self.insertar(" " * (4 - self.col % 4))
            return
        self._antes_de_cambiar()
        f1, f2 = (sel[0][0], sel[1][0]) if sel else (self.fila, self.fila)
        for f in range(f1, f2 + 1):
            if menos:
                quitar = min(4, len(self.lineas[f]) - len(self.lineas[f].lstrip(" ")))
                self.lineas[f] = self.lineas[f][quitar:]
                if f == self.fila:
                    self.col = max(0, self.col - quitar)
            else:
                self.lineas[f] = "    " + self.lineas[f]
                if f == self.fila:
                    self.col += 4
        if self.ancla:
            self.ancla = (self.ancla[0], min(self.ancla[1], len(self.lineas[self.ancla[0]])))

    def comentar(self) -> None:
        sel = self._seleccion()
        f1, f2 = (sel[0][0], sel[1][0]) if sel else (self.fila, self.fila)
        self._antes_de_cambiar()
        filas = [f for f in range(f1, f2 + 1) if self.lineas[f].strip()]
        quitar = filas and all(self.lineas[f].lstrip().startswith("#") for f in filas)
        for f in filas:
            linea = self.lineas[f]
            sangria = len(linea) - len(linea.lstrip())
            if quitar:
                resto = linea[sangria:]
                resto = resto[2:] if resto.startswith("# ") else resto[1:]
                self.lineas[f] = linea[:sangria] + resto
            else:
                self.lineas[f] = linea[:sangria] + "# " + linea[sangria:]
        self.col = min(self.col, len(self.lineas[self.fila]))

    def _volver(self, pila: list, otra: list) -> None:
        if not pila:
            return
        otra.append(self._foto())
        self.lineas, self.fila, self.col = pila.pop()
        self.lineas = list(self.lineas)
        self.ancla = None
        self.sucio = True
        self._a_la_vista()

    # Movimiento

    def _mover(self, fila: int, col: int, seleccionar: bool) -> None:
        if seleccionar and self.ancla is None:
            self.ancla = (self.fila, self.col)
        if not seleccionar:
            self.ancla = None
        self.fila = max(0, min(fila, len(self.lineas) - 1))
        self.col = max(0, min(col, len(self.lineas[self.fila])))
        self._a_la_vista()

    def _palabra(self, fila: int, col: int, paso: int) -> int:
        linea = self.lineas[fila]
        i = col
        if paso < 0:
            while i > 0 and not linea[i - 1].isalnum() and linea[i - 1] != "_":
                i -= 1
            while i > 0 and (linea[i - 1].isalnum() or linea[i - 1] == "_"):
                i -= 1
        else:
            while i < len(linea) and not linea[i].isalnum() and linea[i] != "_":
                i += 1
            while i < len(linea) and (linea[i].isalnum() or linea[i] == "_"):
                i += 1
        return i

    def _visibles(self) -> int:
        return max(1, (self.rect.h - 40) // self.alto)

    def _a_la_vista(self) -> None:
        if self.fila < self.arriba:
            self.arriba = self.fila
        elif self.fila >= self.arriba + self._visibles():
            self.arriba = self.fila - self._visibles() + 1
        x = self.fuente.size(self.lineas[self.fila][:self.col])[0]
        ancho = self.rect.w - 64
        if x - self.izquierda > ancho - 20:
            self.izquierda = x - ancho + 60
        elif x < self.izquierda:
            self.izquierda = max(0, x - 40)

    def _posicion(self, punto: tuple[int, int]) -> tuple[int, int]:
        fila = self.arriba + (punto[1] - self.rect.y - 34) // self.alto
        fila = max(0, min(fila, len(self.lineas) - 1))
        x = punto[0] - (self.rect.x + 52) + self.izquierda
        linea = self.lineas[fila]
        col = 0
        while col < len(linea) and self.fuente.size(linea[:col + 1])[0] - self.ancho / 2 < x:
            col += 1
        return fila, col

    # Eventos

    def evento(self, e: pygame.event.Event) -> bool:
        """Devuelve "guardar" si se pidió guardar, True si el evento era suyo, False si no."""
        if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
            self.foco = self.rect.collidepoint(e.pos)
            if not self.foco:
                return False
            fila, col = self._posicion(e.pos)
            ahora = time.monotonic()
            if ahora - self.ultimo_clic[0] < 0.35 and self.ultimo_clic[1] == (fila, col):
                inicio = self._palabra(fila, min(col + 1, len(self.lineas[fila])), -1)
                fin = self._palabra(fila, col, 1)
                self.ancla, self.fila, self.col = (fila, inicio), fila, fin
            else:
                seleccionar = bool(pygame.key.get_mods() & pygame.KMOD_SHIFT)
                self._mover(fila, col, seleccionar)
                if not seleccionar:
                    self.ancla = (fila, col)
                self.arrastrando = True
            self.ultimo_clic = (ahora, (fila, col))
            return True
        if e.type == pygame.MOUSEBUTTONUP and e.button == 1:
            self.arrastrando = False
            return False
        if e.type == pygame.MOUSEMOTION and self.arrastrando:
            fila, col = self._posicion(e.pos)
            self.fila, self.col = fila, col
            self._a_la_vista()
            return True
        if e.type == pygame.MOUSEWHEEL and self.rect.collidepoint(pygame.mouse.get_pos()):
            self.arriba = max(0, min(self.arriba - e.y * 3, max(0, len(self.lineas) - self._visibles())))
            return True
        if not self.foco:
            return False
        if e.type == pygame.TEXTINPUT:
            self.insertar(e.text, agrupar=True)
            return True
        if e.type != pygame.KEYDOWN:
            return False
        ctrl = e.mod & pygame.KMOD_CTRL
        shift = bool(e.mod & pygame.KMOD_SHIFT)
        k = e.key
        if ctrl:
            if k == pygame.K_s:
                return "guardar"
            if k == pygame.K_z and not shift:
                self._volver(self.deshacer, self.rehacer)
            elif k in (pygame.K_y,) or (k == pygame.K_z and shift):
                self._volver(self.rehacer, self.deshacer)
            elif k in (pygame.K_c, pygame.K_x):
                texto = self.texto_seleccionado() or (self.lineas[self.fila] + "\n")
                try:
                    pygame.scrap.put_text(texto)
                except Exception:
                    pass
                if k == pygame.K_x:
                    self._antes_de_cambiar()
                    if not self._borrar_seleccion():
                        del self.lineas[self.fila]
                        if not self.lineas:
                            self.lineas = [""]
                        self._mover(self.fila, self.col, False)
            elif k == pygame.K_v:
                try:
                    texto = pygame.scrap.get_text()
                except Exception:
                    texto = ""
                if texto:
                    self.insertar(texto)
            elif k == pygame.K_a:
                self.ancla = (0, 0)
                self.fila, self.col = len(self.lineas) - 1, len(self.lineas[-1])
            elif k in (pygame.K_SLASH, pygame.K_KP_DIVIDE, pygame.K_7):
                self.comentar()
            elif k == pygame.K_LEFT:
                self._mover(self.fila, self._palabra(self.fila, self.col, -1), shift)
            elif k == pygame.K_RIGHT:
                self._mover(self.fila, self._palabra(self.fila, self.col, 1), shift)
            elif k == pygame.K_HOME:
                self._mover(0, 0, shift)
            elif k == pygame.K_END:
                self._mover(len(self.lineas) - 1, len(self.lineas[-1]), shift)
            else:
                return False
            return True
        if k in (pygame.K_RETURN, pygame.K_KP_ENTER):
            self.nueva_linea()
        elif k == pygame.K_BACKSPACE:
            self.borrar_atras()
        elif k == pygame.K_DELETE:
            self.borrar_delante()
        elif k == pygame.K_TAB:
            self.sangrar(menos=shift)
        elif k == pygame.K_LEFT:
            if self.col == 0 and self.fila > 0:
                self._mover(self.fila - 1, len(self.lineas[self.fila - 1]), shift)
            else:
                self._mover(self.fila, self.col - 1, shift)
        elif k == pygame.K_RIGHT:
            if self.col == len(self.lineas[self.fila]) and self.fila < len(self.lineas) - 1:
                self._mover(self.fila + 1, 0, shift)
            else:
                self._mover(self.fila, self.col + 1, shift)
        elif k == pygame.K_UP:
            self._mover(self.fila - 1, self.col, shift)
        elif k == pygame.K_DOWN:
            self._mover(self.fila + 1, self.col, shift)
        elif k == pygame.K_HOME:
            linea = self.lineas[self.fila]
            primera = len(linea) - len(linea.lstrip(" "))
            self._mover(self.fila, 0 if self.col == primera else primera, shift)
        elif k == pygame.K_END:
            self._mover(self.fila, len(self.lineas[self.fila]), shift)
        elif k == pygame.K_PAGEUP:
            self._mover(self.fila - self._visibles(), self.col, shift)
        elif k == pygame.K_PAGEDOWN:
            self._mover(self.fila + self._visibles(), self.col, shift)
        else:
            return False
        return True

    # Dibujo

    def dibujar(self, s: pygame.Surface, dt: float) -> None:
        self.t += dt
        r = self.rect
        px.marco(s, r, FONDO, px.AZUL if self.foco else px.GRIS, px.CELESTE if self.foco else px.PLATA)
        pestana = pygame.Rect(r.x + 10, r.y + 6, 0, 22)
        nombre = px.letra(20).render(self.ruta.name, False, px.BLANCO)
        pestana.w = nombre.get_width() + (34 if self.sucio else 20)
        pygame.draw.rect(s, px.GRAFITO, pestana)
        s.blit(nombre, (pestana.x + 10, pestana.y + 2))
        if self.sucio:
            pygame.draw.rect(s, px.AMARILLO, (pestana.right - 16, pestana.y + 8, 6, 6))
        ayuda = px.letra(18).render(self.ayuda, False, px.PLATA)
        s.blit(ayuda, (r.right - ayuda.get_width() - 12, r.y + 9))
        zona = pygame.Rect(r.x + 4, r.y + 32, r.w - 8, r.h - 36)
        texto_zona = pygame.Rect(zona.x + 46, zona.y, zona.w - 46, zona.h)
        s.set_clip(zona)
        sel = self._seleccion()
        abierta = None
        for i in range(0, self.arriba):
            _, abierta = colorear(self.lineas[i], abierta)
        y = zona.y + 2
        for fila in range(self.arriba, min(len(self.lineas), self.arriba + self._visibles() + 1)):
            linea = self.lineas[fila]
            if fila == self.marca:
                pygame.draw.rect(s, (80, 30, 44), (zona.x, y, zona.w, self.alto))
                pygame.draw.rect(s, px.ROJO, (zona.x, y, 4, self.alto))
            elif fila == self.fila and self.foco:
                pygame.draw.rect(s, LINEA_ACTUAL, (zona.x, y, zona.w, self.alto))
            numero = self.fuente.render(str(fila + 1), True, px.ROJO if fila == self.marca else NUMEROS)
            s.blit(numero, (zona.x + 38 - numero.get_width(), y + 2))
            s.set_clip(texto_zona)
            x0 = zona.x + 48 - self.izquierda
            if sel and sel[0][0] <= fila <= sel[1][0]:
                c1 = sel[0][1] if fila == sel[0][0] else 0
                c2 = sel[1][1] if fila == sel[1][0] else len(linea) + 1
                a = self.fuente.size(linea[:c1])[0]
                b = self.fuente.size(linea[:c2])[0] if c2 <= len(linea) else self.fuente.size(linea)[0] + self.ancho
                pygame.draw.rect(s, SELECCION, (x0 + a, y, max(2, b - a), self.alto))
            trozos, abierta = colorear(linea, abierta)
            x = x0
            for texto, color in trozos:
                if texto:
                    img = self.fuente.render(texto, True, color)
                    s.blit(img, (x, y + 1))
                    x += img.get_width()
            if fila == self.fila and self.foco and int(self.t * 2.2) % 2 == 0:
                cx = x0 + self.fuente.size(linea[:self.col])[0]
                pygame.draw.rect(s, px.AGUA, (cx, y + 2, 2, self.alto - 4))
            s.set_clip(zona)
            y += self.alto
        s.set_clip(None)
        pygame.draw.line(s, px.GRAFITO, (zona.x + 44, zona.y), (zona.x + 44, zona.bottom))
