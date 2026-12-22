#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
install -m 644 apps/control/desktop_icons.py apps/control/gnome_mode.py apps/control/desktop_app.py apps/control/theme.py apps/control/host_channel.py apps/control/control.py apps/control/displays.py apps/control/i18n.py /opt/open-parsec/apps/control/
install -m 644 scripts/setup-desktop.py /opt/open-parsec/scripts/setup-desktop.py
install -d /opt/open-parsec/apps/control/assets
install -m 644 apps/control/assets/* /opt/open-parsec/apps/control/assets/
install -d /usr/share/icons/hicolor/256x256/apps
install -m 644 apps/control/assets/openparsec.png /usr/share/icons/hicolor/256x256/apps/org.openparsec.Desktop.png
install -m 644 packaging/openparsec/org.openparsec.Desktop.desktop /usr/share/applications/
rm -f /usr/share/applications/open-parsec.desktop
update-desktop-database /usr/share/applications || true
install -m 755 bin/open-parsecd /opt/open-parsec/bin/open-parsecd.new
mv /opt/open-parsec/bin/open-parsecd.new /opt/open-parsec/bin/open-parsecd
# Hosting follows the Open Parsec window: restart only a service already running.
if [ -x /usr/libexec/openparsec-service ] && /usr/libexec/openparsec-service status >/dev/null 2>&1; then
    /usr/libexec/openparsec-service restart
elif [ -x /usr/local/libexec/openparsec-service ] && /usr/local/libexec/openparsec-service status >/dev/null 2>&1; then
    /usr/local/libexec/openparsec-service restart
elif command -v systemctl >/dev/null 2>&1 && systemctl is-active --quiet open-parsecd.service; then
    systemctl restart open-parsecd.service
fi
