import os


def main() -> None:
    os.environ.setdefault("SDL_VIDEO_X11_WMCLASS", "orbita")
    os.environ.setdefault("SDL_VIDEO_WAYLAND_WMCLASS", "orbita")
    from .ui.app import App

    App().correr()


if __name__ == "__main__":
    main()
