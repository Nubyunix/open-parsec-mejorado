#!/bin/sh
# Install the reviewed application, never drivers. Does not start hosting.
set -eu
cd "$(dirname "$0")/.."
[ "$(id -u)" = 0 ] || { echo 'Run with sudo from the graphical desktop session.' >&2; exit 2; }
owner=${SUDO_UID:-}
case "$owner" in ''|*[!0-9]*|0) echo 'SUDO_UID must identify the desktop user.' >&2; exit 2;; esac
[ -x bin/open-parsecd ] && [ -x bin/open-parsec-probe ] || { echo 'Build with scripts/build-openparsec.sh first.' >&2; exit 2; }

init=${OPENPARSEC_INIT:-}
if [ -z "$init" ]; then
    if [ -d /run/systemd/system ]; then
        init=systemd
    elif command -v sv >/dev/null 2>&1; then
        init=runit
    else
        echo 'No supported service manager detected (systemd or runit).' >&2
        exit 2
    fi
fi
case "$init" in systemd|runit) ;; *) echo 'OPENPARSEC_INIT must be systemd or runit.' >&2; exit 2;; esac
if [ "$init" = runit ] && ! command -v sv >/dev/null 2>&1; then
    echo 'runit was selected but sv is missing.' >&2
    exit 2
fi

if [ "$init" = systemd ] && command -v systemctl >/dev/null 2>&1; then
    if systemctl is-active --quiet lowlatd.service 2>/dev/null; then
        echo 'Stop the Lowlat service before installing to avoid competing hosts.' >&2; exit 2
    fi
fi
username=$(id -nu "$owner")
case "$username" in ''|*[!a-zA-Z0-9_.-]*) echo "Unsupported local username" >&2; exit 2;; esac
owner_uid=$(id -u "$username")

install -d /opt/open-parsec/bin /opt/open-parsec/apps/control/assets /opt/open-parsec/scripts
install -d /usr/bin /usr/libexec /usr/share/polkit-1/actions /etc/polkit-1/rules.d
install -d /usr/share/applications /usr/share/icons/hicolor/256x256/apps /usr/share/doc/open-parsec /etc/openparsec

install -m 755 packaging/openparsec/openparsec-apply /usr/libexec/openparsec-apply
install -m 755 packaging/openparsec/openparsec-service /usr/libexec/openparsec-service
install -m 644 packaging/openparsec/org.openparsec.apply.policy /usr/share/polkit-1/actions/
rule=$(mktemp)
trap 'rm -f "$rule"' EXIT
sed "s/@OWNER@/$username/g" packaging/openparsec/49-openparsec.rules > "$rule"
install -m 644 "$rule" /etc/polkit-1/rules.d/49-openparsec.rules

for binary in open-parsecd open-parsec-probe; do
    install -m 755 "bin/$binary" "/opt/open-parsec/bin/$binary.new"
    mv -f "/opt/open-parsec/bin/$binary.new" "/opt/open-parsec/bin/$binary"
done
install -m 755 open-parsec /opt/open-parsec/
install -m 644 apps/control/displays.py apps/control/i18n.py apps/control/theme.py apps/control/clipboard_gnome.py \
    apps/control/gnome_mode.py apps/control/desktop_icons.py apps/control/desktop_app.py \
    apps/control/host_channel.py apps/control/control.py apps/control/index.html \
    apps/control/app.js apps/control/style.css /opt/open-parsec/apps/control/
install -m 644 apps/control/assets/* /opt/open-parsec/apps/control/assets/
install -m 644 scripts/setup-desktop.py /opt/open-parsec/scripts/setup-desktop.py
install -m 755 scripts/uninstall-openparsec.sh /opt/open-parsec/scripts/uninstall-openparsec.sh

install -m 644 packaging/openparsec/org.openparsec.Desktop.desktop /usr/share/applications/
install -m 644 apps/control/assets/openparsec.png /usr/share/icons/hicolor/256x256/apps/org.openparsec.Desktop.png
rm -f /usr/share/applications/open-parsec.desktop
if command -v update-desktop-database >/dev/null 2>&1; then update-desktop-database /usr/share/applications || true; fi
if command -v gtk-update-icon-cache >/dev/null 2>&1; then gtk-update-icon-cache -f /usr/share/icons/hicolor || true; fi
ln -sf /opt/open-parsec/open-parsec /usr/bin/open-parsec
install -m 755 scripts/open-parsec-login.py /usr/bin/open-parsec-login
install -m 644 LICENSE UPSTREAM.md README.md RELEASE-NOTES.md /usr/share/doc/open-parsec/
rm -f /usr/local/bin/open-parsec /usr/local/bin/open-parsec-login \
      /usr/local/libexec/openparsec-apply /usr/local/libexec/openparsec-service

if [ ! -e /etc/openparsec/settings.env ]; then
    python3 -B - "$owner_uid" /opt/open-parsec/apps/control/control.py /etc/openparsec/settings.env <<'PY'
import importlib.util, sys
from pathlib import Path
spec = importlib.util.spec_from_file_location('c', sys.argv[2])
c = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c)
c.atomic(Path(sys.argv[3]), c.environment(c.DEFAULT | {'owner_uid': int(sys.argv[1]), 'output': ''}))
PY
fi
if [ ! -e /etc/openparsec/session.env ]; then
    install -m 600 /dev/null /etc/openparsec/session.env
    printf 'KESSEL_SESSION=\n' > /etc/openparsec/session.env
fi
chmod 600 /etc/openparsec/settings.env /etc/openparsec/session.env 2>/dev/null || true

if [ "$init" = systemd ]; then
    install -d /etc/systemd/system /etc/systemd/user
    install -m 644 packaging/openparsec/open-parsecd.service /etc/systemd/system/
    install -m 644 packaging/openparsec/open-parsec-session.service /etc/systemd/user/
    if command -v systemctl >/dev/null 2>&1 && [ -d /run/systemd/system ]; then
        systemctl daemon-reload
        # Hosting follows the Open Parsec window; never start it at boot.
        systemctl disable open-parsecd.service >/dev/null 2>&1 || true
    fi
else
    install -d /etc/sv/open-parsecd/log /var/log/open-parsecd
    chmod 755 /var/log/open-parsecd
    install -m 755 packaging/openparsec/runit/open-parsecd/run /etc/sv/open-parsecd/run
    install -m 755 packaging/openparsec/runit/open-parsecd/log/run /etc/sv/open-parsecd/log/run
    install -m 644 /dev/null /etc/sv/open-parsecd/down
    if [ -d /run/runit ]; then
        ln -sfn /run/runit/supervise.open-parsecd /etc/sv/open-parsecd/supervise
        ln -sfn /run/runit/supervise.open-parsecd-log /etc/sv/open-parsecd/log/supervise
    fi
    if [ -d /var/service ]; then
        ln -sfn /etc/sv/open-parsecd /var/service/open-parsecd
    elif [ -d /etc/runit/runsvdir/current ]; then
        ln -sfn /etc/sv/open-parsecd /etc/runit/runsvdir/current/open-parsecd
    fi
fi
printf 'Installed. Hosting has not started. Sign in: sudo open-parsec-login --install\n'
if [ "$init" = systemd ]; then
    printf 'The host starts when Open Parsec opens and stops when it closes.\n'
else
    printf 'The runit service is supervised in the down state; Open Parsec starts it while open.\n'
fi
