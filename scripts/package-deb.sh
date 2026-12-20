#!/bin/sh
# Build a Debian package (.deb) for Open Parsec mejorado.
# Usage: scripts/package-deb.sh [version]   (binaries must already exist in bin/)
set -eu
cd "$(dirname "$0")/.."
version=${1:-0.2.0-mejorado3}
file_version=${2:-0.2.0}
case "$version" in ''|*[!0-9A-Za-z.+~-]*) echo 'Invalid package version' >&2; exit 2;; esac
for tool in dpkg-deb install strip md5sum; do
    command -v "$tool" >/dev/null || { echo "Missing required tool: $tool" >&2; exit 2; }
done
[ -x bin/open-parsecd ] && [ -x bin/open-parsec-probe ] || { echo 'Build binaries first: sh scripts/build-openparsec.sh release' >&2; exit 2; }

stage=$(mktemp -d "${TMPDIR:-/tmp}/open-parsec-deb.XXXXXX")
trap 'rm -rf "$stage"' EXIT
root="$stage/root"
mkdir -p "$root/DEBIAN" "$root/opt/open-parsec/bin" "$root/opt/open-parsec/apps/control/assets" \
    "$root/opt/open-parsec/scripts" "$root/usr/bin" "$root/usr/libexec" \
    "$root/usr/share/polkit-1/actions" "$root/usr/share/applications" \
    "$root/usr/share/icons/hicolor/256x256/apps" "$root/usr/share/open-parsec" \
    "$root/usr/share/doc/open-parsec" "$root/etc/systemd/system" "$root/etc/systemd/user" \
    "$root/etc/openparsec" "$root/etc/polkit-1/rules.d"

# Binaries (stripped copies; bin/ itself is not modified).
install -m 755 bin/open-parsecd "$root/opt/open-parsec/bin/open-parsecd"
install -m 755 bin/open-parsec-probe "$root/opt/open-parsec/bin/open-parsec-probe"
strip "$root/opt/open-parsec/bin/open-parsecd" "$root/opt/open-parsec/bin/open-parsec-probe"

# Control application and helpers.
install -m 755 open-parsec "$root/opt/open-parsec/open-parsec"
install -m 644 apps/control/displays.py apps/control/i18n.py apps/control/clipboard_gnome.py \
    apps/control/gnome_mode.py apps/control/desktop_icons.py apps/control/desktop_app.py \
    apps/control/host_channel.py apps/control/control.py apps/control/index.html \
    apps/control/app.js apps/control/style.css "$root/opt/open-parsec/apps/control/"
install -m 644 apps/control/assets/* "$root/opt/open-parsec/apps/control/assets/"
install -m 644 scripts/setup-desktop.py "$root/opt/open-parsec/scripts/setup-desktop.py"
install -m 755 scripts/uninstall-openparsec.sh "$root/opt/open-parsec/scripts/uninstall-openparsec.sh"
install -m 755 packaging/openparsec/openparsec-apply "$root/usr/libexec/openparsec-apply"
install -m 755 packaging/openparsec/openparsec-service "$root/usr/libexec/openparsec-service"
install -m 755 scripts/open-parsec-login.py "$root/usr/bin/open-parsec-login"
ln -s /opt/open-parsec/open-parsec "$root/usr/bin/open-parsec"

# System integration.
install -m 644 packaging/openparsec/org.openparsec.apply.policy "$root/usr/share/polkit-1/actions/"
install -m 644 packaging/openparsec/49-openparsec.rules "$root/usr/share/open-parsec/49-openparsec.rules.in"
install -m 644 packaging/openparsec/org.openparsec.Desktop.desktop "$root/usr/share/applications/"
install -m 644 apps/control/assets/openparsec.png "$root/usr/share/icons/hicolor/256x256/apps/org.openparsec.Desktop.png"
install -m 644 packaging/openparsec/open-parsecd.service "$root/etc/systemd/system/"
install -m 644 packaging/openparsec/open-parsec-session.service "$root/etc/systemd/user/"
install -m 644 LICENSE UPSTREAM.md README.md RELEASE-NOTES.md "$root/usr/share/doc/open-parsec/"
cat > "$root/usr/share/doc/open-parsec/copyright" <<'EOF'
Format: https://www.debian.org/doc/packaging-manuals/copyright-format/1.0/
Upstream-Name: Open Parsec
Source: https://github.com/cottarts/Open-Parsec-for-Linux
Fork: https://github.com/Nubyunix/open-parsec-mejorado
Comment: Fork no oficial basado en Open Parsec 0.2.0. Licencia MIT; avisos de upstream en UPSTREAM.md.

Files: *
Copyright: 2026 Nguyen Duy <wuuyi123@gmail.com>
License: MIT

License: MIT
 Permission is hereby granted, free of charge, to any person obtaining a copy
 of this software and associated documentation files (the "Software"), to deal
 in the Software without restriction, including without limitation the rights
 to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
 copies of the Software, and to permit persons to whom the Software is
 furnished to do so, subject to the following conditions:
 .
 The above copyright notice and this permission notice shall be included in all
 copies or substantial portions of the Software.
 .
 THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
 IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
 FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
 AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
 LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
 OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
 SOFTWARE.
EOF

printf '/etc/systemd/system/open-parsecd.service\n/etc/systemd/user/open-parsec-session.service\n' > "$root/DEBIAN/conffiles"

cat > "$root/DEBIAN/postinst" <<'EOF'
#!/bin/sh
set -e

if [ "$1" = "configure" ]; then
    OWNER=""
    for candidate in \
        "$(id -nu "${PKEXEC_UID:-0}" 2>/dev/null || true)" \
        "${SUDO_USER:-}" \
        "$(loginctl list-sessions --no-legend 2>/dev/null | awk '$3 != "root" { print $3; exit }')" \
        "$(getent passwd | awk -F: '$3 >= 1000 && $3 < 60000 && $7 !~ /(nologin|false)$/ { print $1; exit }')"
    do
        case "$candidate" in ''|root) continue;; esac
        if id "$candidate" >/dev/null 2>&1; then OWNER="$candidate"; break; fi
    done
    if [ -n "$OWNER" ]; then OWNER_UID=$(id -u "$OWNER"); else OWNER_UID=1000; fi

    install -d -m 755 /etc/openparsec /etc/polkit-1/rules.d
    if [ -n "$OWNER" ] && [ ! -e /etc/polkit-1/rules.d/49-openparsec.rules ]; then
        sed "s/@OWNER@/$OWNER/g" /usr/share/open-parsec/49-openparsec.rules.in > /etc/polkit-1/rules.d/49-openparsec.rules
        chmod 644 /etc/polkit-1/rules.d/49-openparsec.rules
    fi
    if [ ! -e /etc/openparsec/settings.env ]; then
        python3 - "$OWNER_UID" <<'PY'
import importlib.util, sys
from pathlib import Path
spec = importlib.util.spec_from_file_location('openparsec_control', '/opt/open-parsec/apps/control/control.py')
c = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c)
c.atomic(Path('/etc/openparsec/settings.env'),
         c.environment(c.DEFAULT | {'owner_uid': int(sys.argv[1]), 'output': ''}))
PY
    fi
    if [ ! -e /etc/openparsec/session.env ]; then
        install -m 600 /dev/null /etc/openparsec/session.env
        printf 'KESSEL_SESSION=\n' > /etc/openparsec/session.env
    fi
    chmod 600 /etc/openparsec/settings.env /etc/openparsec/session.env 2>/dev/null || true
    rm -f /usr/local/bin/open-parsec /usr/local/bin/open-parsec-login \
          /usr/local/libexec/openparsec-apply /usr/local/libexec/openparsec-service

    update-desktop-database /usr/share/applications >/dev/null 2>&1 || true
    if command -v gtk-update-icon-cache >/dev/null 2>&1; then
        gtk-update-icon-cache -f /usr/share/icons/hicolor >/dev/null 2>&1 || true
    fi
    if [ -d /run/systemd/system ]; then
        systemctl daemon-reload >/dev/null 2>&1 || true
        if [ -x /usr/libexec/openparsec-service ]; then
            /usr/libexec/openparsec-service enable >/dev/null 2>&1 || true
            if [ -n "${2:-}" ] && /usr/libexec/openparsec-service status >/dev/null 2>&1; then
                /usr/libexec/openparsec-service restart >/dev/null 2>&1 || true
            fi
        else
            systemctl enable open-parsecd.service >/dev/null 2>&1 || true
            if [ -n "${2:-}" ]; then systemctl try-restart open-parsecd.service >/dev/null 2>&1 || true; fi
        fi
    fi

    if [ -z "${2:-}" ]; then
        echo "Open Parsec instalado. Para terminar en tu sesion de escritorio:"
        echo "  1) sudo open-parsec-login --install"
        echo "  2) systemctl --user daemon-reload && systemctl --user enable --now open-parsec-session.service"
        echo "  3) python3 /opt/open-parsec/scripts/setup-desktop.py"
    fi
fi
EOF

cat > "$root/DEBIAN/prerm" <<'EOF'
#!/bin/sh
set -e
if [ "$1" = "remove" ] || [ "$1" = "deconfigure" ]; then
    if [ -d /run/systemd/system ]; then
        if [ -x /usr/libexec/openparsec-service ]; then
            /usr/libexec/openparsec-service disable >/dev/null 2>&1 || true
        else
            systemctl disable --now open-parsecd.service >/dev/null 2>&1 || true
        fi
    fi
fi
EOF

cat > "$root/DEBIAN/postrm" <<'EOF'
#!/bin/sh
set -e
if [ "$1" = "remove" ] || [ "$1" = "purge" ]; then
    rm -f /etc/polkit-1/rules.d/49-openparsec.rules
    if [ -d /run/systemd/system ]; then systemctl daemon-reload >/dev/null 2>&1 || true; fi
    update-desktop-database /usr/share/applications >/dev/null 2>&1 || true
    if command -v gtk-update-icon-cache >/dev/null 2>&1; then
        gtk-update-icon-cache -f /usr/share/icons/hicolor >/dev/null 2>&1 || true
    fi
fi
EOF
chmod 755 "$root/DEBIAN/postinst" "$root/DEBIAN/prerm" "$root/DEBIAN/postrm"

size=$(du -sk --exclude=DEBIAN "$root" | cut -f1)
cat > "$root/DEBIAN/control" <<EOF
Package: open-parsec
Version: $version
Section: net
Priority: optional
Architecture: amd64
Depends: pkexec | policykit-1, polkitd | policykit-1, python3, python3-gi, gir1.2-gtk-3.0, libayatana-appindicator3-1, desktop-file-utils, libvulkan1, libegl1, libgbm1, libpulse0, libopus0, libssl3t64 | libssl3, libdrm2, ca-certificates, xterm | x-terminal-emulator, systemd
Maintainer: Nubyunix <278818735+Nubyunix@users.noreply.github.com>
Installed-Size: $size
Homepage: https://github.com/Nubyunix/open-parsec-mejorado
Description: Open Parsec host for Linux (fork mejorado)
 Host de Parsec para clientes de Parsec sobre Linux, con captura DRM/Vulkan
 y codificacion por hardware H.264/HEVC. Esta version modificada agrega soporte
 para niri/Wayland (conectores HDMI-A-1/HDMI-A-2), interfaz en espanol,
 aprobacion de invitados, permisos de entrada, techo de codec H.264,
 correcciones de NVENC y salida dual.
EOF

(cd "$root" && find . -path ./DEBIAN -prune -o -type f ! -path './etc/systemd/system/open-parsecd.service' \
    ! -path './etc/systemd/user/open-parsec-session.service' -print0 \
    | sort -z | xargs -0 md5sum | sed 's|  \./|  |') > "$root/DEBIAN/md5sums"

# Normalize permissions (build umask may be 002).
find "$root" -path "$root/DEBIAN" -prune -o -type d -exec chmod 755 {} +
chmod 644 "$root/usr/share/doc/open-parsec/"*

mkdir -p dist
deb="dist/open-parsec_${file_version}_amd64.deb"
dpkg-deb --root-owner-group --build "$root" "$deb" >/dev/null
(cd dist && sha256sum "$(basename "$deb")" > "$(basename "$deb").sha256")
printf 'Package: %s\n' "$deb"
