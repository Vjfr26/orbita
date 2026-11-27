# Órbita

Juego para aprender y practicar Python arreglando tickets de una estación espacial. Cada ticket es código de verdad: se edita en VS Code y Órbita pasa las pruebas con pytest cada vez que guardas.

Diez sectores de ocho tickets, de lo básico a un proyecto completo, y un modo práctica (tecla P) con reto del día, ejercicios generados y repasos.

## Arrancar

```
python3 -m venv .venv
.venv/bin/pip install -e .
.venv/bin/orbita
```

Los tickets se copian en `~/Documents/Orbita` (o en `ORBITA_ESPACIO`). El progreso se guarda en `~/.local/share/orbita/progreso.json`.

Las pistas las da Luna si su motor está encendido en `http://127.0.0.1:8090` (se cambia con `ORBITA_LUNA`).

## Instalar

```
./empaquetar/construir.sh
```

Deja en `dist/` un AppImage, que se abre con doble clic, y un `.deb` (`sudo apt install ./dist/orbita_1.0.0_amd64.deb`). Los dos llevan su propio Python 3.11.

## Pruebas

```
.venv/bin/python -m pytest
```
