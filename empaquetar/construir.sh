#!/usr/bin/env bash
# Construye dist/Orbita-VERSION-x86_64.AppImage y dist/orbita_VERSION_amd64.deb.
# Llevan su propio Python 3.11, así que no dependen del Python del sistema.
set -euo pipefail

RAIZ="$(cd "$(dirname "$0")/.." && pwd)"
VERSION="$(sed -n 's/^version = "\(.*\)"$/\1/p' "$RAIZ/pyproject.toml")"
PYTHON_URL="https://github.com/astral-sh/python-build-standalone/releases/download/20261110/cpython-3.11.18%2B20261110-x86_64-unknown-linux-gnu-install_only.tar.gz"
PYTHON_SHA256="ac0b758b6ae4ba1cb87f7091eb6bb17c9a383a9bcdb5c18493cdd4f34e35ae8c"
CACHE="${XDG_CACHE_HOME:-$HOME/.cache}/orbita-empaquetar"
OBRA="$RAIZ/build/paquete"
DIST="$RAIZ/dist"
RUNTIME_URL="https://github.com/AppImage/type2-runtime/releases/download/20251108/runtime-x86_64"
RUNTIME_SHA256="2fca8b443c92510f1483a883f60061ad09b46b978b2631c807cd873a47ec260d"

descargar() {  # descargar URL SHA256 DESTINO: sólo se usa si la suma coincide
    if [ -f "$3" ] && echo "$2  $3" | sha256sum -c --status; then
        return
    fi
    echo "Descargando $(basename "$3")…"
    curl -fsSL --retry 3 -o "$3.part" "$1"
    if ! echo "$2  $3.part" | sha256sum -c --status; then
        rm -f "$3.part"
        echo "La suma SHA-256 de $(basename "$3") no coincide: no sigo." >&2
        exit 1
    fi
    mv "$3.part" "$3"
}

mkdir -p "$CACHE" "$DIST"
python_tar="$CACHE/cpython-3.11.18-20261110.tar.gz"
descargar "$PYTHON_URL" "$PYTHON_SHA256" "$python_tar"
RUNTIME="${APPIMAGE_RUNTIME:-$CACHE/runtime-20251108/runtime-x86_64}"
if [ -z "${APPIMAGE_RUNTIME:-}" ]; then
    mkdir -p "$(dirname "$RUNTIME")"
    descargar "$RUNTIME_URL" "$RUNTIME_SHA256" "$RUNTIME"
fi

rm -rf "${OBRA:?}"
mkdir -p "$OBRA/AppDir/usr"
tar -xzf "$python_tar" -C "$OBRA/AppDir/usr"
PYDIR="$OBRA/AppDir/usr/python"
PY="$PYDIR/bin/python3"

echo "Instalando Órbita y sus dependencias…"
"$PY" -m pip install -q --disable-pip-version-check --no-warn-script-location --only-binary=:all: -r "$RAIZ/empaquetar/requisitos.txt"
"$PY" -m pip install -q --disable-pip-version-check --no-warn-script-location --no-deps --no-build-isolation "$RAIZ" 2>/dev/null \
    || "$PY" -m pip install -q --disable-pip-version-check --no-warn-script-location --no-deps "$RAIZ"

# Lo que no hace falta para jugar ni para las pruebas del jugador
LIB="$PYDIR/lib/python3.11"
rm -rf "${LIB:?}"/{test,idlelib,tkinter,turtledemo,lib2to3,ensurepip,pydoc_data} "$LIB/turtle.py"
rm -f "$LIB"/lib-dynload/_tkinter*.so
rm -rf "${PYDIR:?}"/lib/{tcl*,tk*,libtcl*,libtk*,itcl*,thread*,tdbc*,pkgconfig} "$PYDIR/include" "$PYDIR/share"
find "$PYDIR" -name "*.a" -delete
strip --strip-unneeded "$PYDIR/lib/libpython3.11.so.1.0" "$PYDIR"/bin/python3.11 "$LIB"/lib-dynload/*.so
"$PY" -m pip uninstall -q -y pip setuptools 2>/dev/null || true
rm -f "$PYDIR"/bin/pip* "$PYDIR"/bin/idle* "$PYDIR"/bin/pydoc* "$PYDIR"/bin/2to3*
find "$PYDIR" -name "__pycache__" -type d -prune -exec rm -rf {} +
# Las misiones son datos para el jugador, y algunas traen errores a propósito: no se compilan
"$PY" -m compileall -q -j 0 -x "/misiones/" "$LIB" >/dev/null

# Comprobación: el Python empaquetado corre pytest sobre un ticket de verdad
ORBITA_ESPACIO="$OBRA/prueba" "$PY" -I - <<'EOF'
import shutil
from orbita import espacio, pruebas
from orbita.contenido import cargar_sectores
ticket = cargar_sectores()[0].tickets[0]
carpeta = espacio.preparar(ticket)
shutil.copy(ticket.carpeta / "referencia.py", espacio.editable(ticket))
r = pruebas.ejecutar(ticket, carpeta)
assert r.ocultas_bien, (r.problema, [(p.nombre, p.mensaje) for p in r.pruebas if not p.bien])
from orbita.contenido import cargar_academia
leccion = cargar_academia().tickets[0]
carpeta = espacio.preparar(leccion)
shutil.copy(leccion.carpeta / "referencia.py", espacio.editable(leccion))
assert pruebas.ejecutar(leccion, carpeta).ocultas_bien
assert pruebas.ejecutar_programa(espacio.ejemplo(leccion)).texto.strip()
import orbita
assert "/build/paquete/" in orbita.__file__, orbita.__file__
print("Comprobado: pytest y las lecciones funcionan dentro del paquete")
EOF
rm -rf "${OBRA:?}/prueba"

# AppImage
cat > "$OBRA/AppDir/AppRun" <<'EOF'
#!/bin/sh
AQUI="$(dirname "$(readlink -f "$0")")"
exec "$AQUI/usr/python/bin/python3" -I -m orbita "$@"
EOF
chmod 755 "$OBRA/AppDir/AppRun"
cp "$RAIZ/empaquetar/orbita.desktop" "$OBRA/AppDir/orbita.desktop"
cp "$RAIZ/orbita/recursos/orbita.png" "$OBRA/AppDir/orbita.png"
ln -s orbita.png "$OBRA/AppDir/.DirIcon"
chmod -R u+rwX,go+rX,go-w "$OBRA/AppDir"

APPIMAGE="$DIST/Orbita-$VERSION-x86_64.AppImage"
if [ -n "$RUNTIME" ] && [ -f "$RUNTIME" ]; then
    mksquashfs "$OBRA/AppDir" "$OBRA/orbita.squashfs" -root-owned -noappend -comp zstd -quiet >/dev/null
    cat "$RUNTIME" "$OBRA/orbita.squashfs" > "$APPIMAGE"
    chmod 755 "$APPIMAGE"
    rm -f "$OBRA/orbita.squashfs"
    echo "Hecho: $APPIMAGE"
else
    echo "Sin runtime de AppImage (APPIMAGE_RUNTIME): no hago el AppImage." >&2
fi

# Paquete .deb
DEB="$OBRA/deb"
mkdir -p "$DEB/DEBIAN" "$DEB/opt/orbita" "$DEB/usr/bin" "$DEB/usr/share/applications" "$DEB/usr/share/icons/hicolor/256x256/apps"
cp -a "$PYDIR" "$DEB/opt/orbita/python"
cat > "$DEB/usr/bin/orbita" <<'EOF'
#!/bin/sh
exec /opt/orbita/python/bin/python3 -I -m orbita "$@"
EOF
chmod 755 "$DEB/usr/bin/orbita"
cp "$RAIZ/empaquetar/orbita.desktop" "$DEB/usr/share/applications/orbita.desktop"
cp "$RAIZ/orbita/recursos/orbita.png" "$DEB/usr/share/icons/hicolor/256x256/apps/orbita.png"
cat > "$DEB/DEBIAN/control" <<EOF
Package: orbita
Version: $VERSION
Architecture: amd64
Maintainer: vjfr26 <110242074+Vjfr26@users.noreply.github.com>
Installed-Size: $(du -sk "$DEB/opt" | cut -f1)
Depends: libc6 (>= 2.17)
Section: education
Priority: optional
Description: Aprender y practicar Python arreglando tickets
 Cada ticket es código de verdad: se edita en VS Code y Órbita pasa las
 pruebas con pytest cada vez que se guarda.
EOF
chmod -R u+rwX,go+rX,go-w "$DEB"
dpkg-deb --root-owner-group -Zxz --build "$DEB" "$DIST/orbita_${VERSION}_amd64.deb" >/dev/null
rm -rf "${DEB:?}"
echo "Hecho: $DIST/orbita_${VERSION}_amd64.deb"
