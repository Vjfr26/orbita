import fcntl
import os
import time


def _ya_abierta(cerrojo) -> bool:
    try:
        fcntl.flock(cerrojo, fcntl.LOCK_EX | fcntl.LOCK_NB)
        return False
    except OSError:
        return True


def _avisar_y_salir() -> None:
    import pygame

    from .ui import pixel as px

    pygame.init()
    pantalla = pygame.display.set_mode((560, 150))
    pygame.display.set_caption("Órbita")
    fin = time.monotonic() + 4
    while time.monotonic() < fin:
        if any(e.type in (pygame.QUIT, pygame.MOUSEBUTTONDOWN, pygame.KEYDOWN) for e in pygame.event.get()):
            break
        pantalla.fill((18, 20, 36))
        px.texto_con_sombra(pantalla, "ÓRBITA YA ESTÁ ABIERTA", px.letra(24, "titulo"), px.AMARILLO, (280, 52), centro=True)
        px.texto_con_sombra(pantalla, "Búscala entre tus ventanas: con dos a la vez se pisarían el progreso.",
                            px.letra(20), px.BLANCO, (280, 98), centro=True)
        pygame.display.flip()
        time.sleep(1 / 30)
    pygame.quit()


def main() -> None:
    os.environ.setdefault("SDL_VIDEO_X11_WMCLASS", "orbita")
    os.environ.setdefault("SDL_VIDEO_WAYLAND_WMCLASS", "orbita")
    from .progreso import archivo_por_defecto

    ruta = archivo_por_defecto().parent / "orbita.lock"
    ruta.parent.mkdir(parents=True, exist_ok=True)
    with open(ruta, "w") as cerrojo:
        if _ya_abierta(cerrojo):
            _avisar_y_salir()
            return
        from .ui.app import App

        App().correr()


if __name__ == "__main__":
    main()
