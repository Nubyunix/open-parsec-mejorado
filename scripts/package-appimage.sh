#!/bin/sh
# Build an AppImage for Open Parsec.
# Usage: scripts/package-appimage.sh [version]   (binaries must already exist in bin/)
set -eu
cd "$(dirname "$0")/.."
version=${1:-0.2.0-mejorado8}
file_version=${2:-0.2.0}
case "$version" in ''|*[!0-9A-Za-z.+~-]*) echo 'Invalid AppImage version' >&2; exit 2;; esac
case "$file_version" in ''|*[!0-9A-Za-z.+~-]*) echo 'Invalid AppImage file version' >&2; exit 2;; esac
for tool in install sed sha256sum; do
    command -v "$tool" >/dev/null || { echo "Missing required tool: $tool" >&2; exit 2; }
done
[ -x bin/open-parsecd ] && [ -x bin/open-parsec-probe ] || { echo 'Build binaries first: sh scripts/build-openparsec.sh release' >&2; exit 2; }

tool=${APPIMAGETOOL:-}
if [ -n "$tool" ]; then
    [ -x "$tool" ] || { echo "APPIMAGETOOL is not executable: $tool" >&2; exit 2; }
elif command -v appimagetool >/dev/null 2>&1; then
    tool=$(command -v appimagetool)
else
    cache=${XDG_CACHE_HOME:-$HOME/.cache}/open-parsec
    mkdir -p "$cache"
    tool="$cache/appimagetool-x86_64.AppImage"
    if [ ! -x "$tool" ]; then
        command -v curl >/dev/null || { echo 'Missing required tool: curl (or set APPIMAGETOOL)' >&2; exit 2; }
        curl -fL --retry 3 -o "$tool" \
            https://github.com/AppImage/appimagetool/releases/download/continuous/appimagetool-x86_64.AppImage
        chmod +x "$tool"
    fi
fi

stage=$(mktemp -d "${TMPDIR:-/tmp}/open-parsec-appimage.XXXXXX")
trap 'rm -rf "$stage"' EXIT HUP INT TERM
appdir="$stage/AppDir"
app="$appdir/opt/open-parsec"
mkdir -p "$appdir/opt/open-parsec/bin" "$appdir/opt/open-parsec/apps/control/assets" \
    "$appdir/opt/open-parsec/scripts" "$appdir/usr/bin" "$appdir/usr/libexec" \
    "$appdir/usr/share/polkit-1/actions" "$appdir/usr/share/open-parsec" \
    "$appdir/usr/share/applications" "$appdir/usr/share/icons/hicolor/256x256/apps" \
    "$appdir/usr/share/doc/open-parsec" "$appdir/etc/systemd/system" "$appdir/etc/systemd/user" \
    "$appdir/etc/sv/open-parsecd/log"

install -m 755 packaging/appimage/AppRun "$appdir/AppRun"
sed "s/@VERSION@/$version/g" packaging/appimage/open-parsec.desktop > "$appdir/open-parsec.desktop"
chmod 644 "$appdir/open-parsec.desktop"
install -m 644 apps/control/assets/openparsec.png "$appdir/open-parsec.png"
ln -s open-parsec.png "$appdir/.DirIcon"
printf '%s\n' "$version" > "$appdir/usr/share/open-parsec/version"

# Host binaries and control application.
install -m 755 bin/open-parsecd bin/open-parsec-probe "$app/bin/"
if command -v strip >/dev/null 2>&1; then
    strip "$app/bin/open-parsecd" "$app/bin/open-parsec-probe" 2>/dev/null || true
fi
install -m 755 open-parsec "$app/open-parsec"
for file in displays.py i18n.py theme.py clipboard_gnome.py gnome_mode.py desktop_icons.py \
    desktop_app.py host_channel.py control.py index.html app.js style.css; do
    install -m 644 "apps/control/$file" "$app/apps/control/$file"
done
install -m 644 apps/control/assets/* "$app/apps/control/assets/"
install -m 644 scripts/setup-desktop.py "$app/scripts/setup-desktop.py"
install -m 755 scripts/uninstall-openparsec.sh "$app/scripts/uninstall-openparsec.sh"

# Root helpers and login client.
install -m 755 packaging/openparsec/openparsec-apply "$appdir/usr/libexec/openparsec-apply"
install -m 755 packaging/openparsec/openparsec-service "$appdir/usr/libexec/openparsec-service"
install -m 755 packaging/appimage/openparsec-appimage-install "$appdir/usr/libexec/openparsec-appimage-install"
install -m 755 scripts/open-parsec-login.py "$appdir/usr/bin/open-parsec-login"

# System integration installed by --install.
install -m 644 packaging/openparsec/org.openparsec.apply.policy "$appdir/usr/share/polkit-1/actions/"
install -m 644 packaging/openparsec/49-openparsec.rules "$appdir/usr/share/open-parsec/49-openparsec.rules.in"
install -m 644 packaging/openparsec/org.openparsec.Desktop.desktop "$appdir/usr/share/applications/"
install -m 644 apps/control/assets/openparsec.png "$appdir/usr/share/icons/hicolor/256x256/apps/org.openparsec.Desktop.png"
install -m 644 packaging/openparsec/open-parsecd.service "$appdir/etc/systemd/system/"
install -m 644 packaging/openparsec/open-parsec-session.service "$appdir/etc/systemd/user/"
install -m 755 packaging/openparsec/runit/open-parsecd/run "$appdir/etc/sv/open-parsecd/run"
install -m 755 packaging/openparsec/runit/open-parsecd/log/run "$appdir/etc/sv/open-parsecd/log/run"
install -m 644 LICENSE UPSTREAM.md README.md RELEASE-NOTES.md "$appdir/usr/share/doc/open-parsec/"

# appimagetool needs an x86_64 runtime and no AppStream catalogue.
outdir="$PWD/dist"
out="$outdir/open-parsec-${file_version}-x86_64.AppImage"
mkdir -p "$outdir"
if [ ! -e /dev/fuse ]; then
    APPIMAGE_EXTRACT_AND_RUN=1
    export APPIMAGE_EXTRACT_AND_RUN
fi
ARCH=x86_64 "$tool" --no-appstream "$appdir" "$out"
chmod 755 "$out"
(cd "$outdir" && sha256sum "open-parsec-${file_version}-x86_64.AppImage" > "open-parsec-${file_version}-x86_64.AppImage.sha256")
printf 'AppImage: dist/open-parsec-%s-x86_64.AppImage\n' "$file_version"
