#!/bin/sh
# Remove program files while preserving account/configuration data by default.
set -eu
[ "$(id -u)" = 0 ] || { echo 'Run with sudo.' >&2; exit 2; }

if [ -d /run/systemd/system ]; then
    if command -v systemctl >/dev/null 2>&1; then
        systemctl disable --now open-parsecd.service >/dev/null 2>&1 || true
    fi
    rm -f /etc/systemd/system/open-parsecd.service /etc/systemd/user/open-parsec-session.service
    if command -v systemctl >/dev/null 2>&1; then systemctl daemon-reload >/dev/null 2>&1 || true; fi
elif command -v sv >/dev/null 2>&1; then
    sv down open-parsecd >/dev/null 2>&1 || true
    rm -f /var/service/open-parsecd
    rm -rf /etc/sv/open-parsecd /var/log/open-parsecd
fi

rm -f /usr/share/applications/org.openparsec.Desktop.desktop /usr/share/applications/open-parsec.desktop
rm -f /usr/share/icons/hicolor/256x256/apps/org.openparsec.Desktop.png
rm -f /usr/bin/open-parsec /usr/bin/open-parsec-login
rm -f /usr/local/bin/open-parsec /usr/local/bin/open-parsec-login
rm -f /etc/polkit-1/rules.d/49-openparsec.rules /usr/share/polkit-1/actions/org.openparsec.apply.policy
rm -f /usr/libexec/openparsec-apply /usr/libexec/openparsec-service
rm -f /usr/local/libexec/openparsec-apply /usr/local/libexec/openparsec-service
rm -rf /usr/share/open-parsec /usr/share/doc/open-parsec /opt/open-parsec

if command -v update-desktop-database >/dev/null 2>&1; then update-desktop-database /usr/share/applications >/dev/null 2>&1 || true; fi
if command -v gtk-update-icon-cache >/dev/null 2>&1; then gtk-update-icon-cache -f /usr/share/icons/hicolor >/dev/null 2>&1 || true; fi

owner_uid=${PKEXEC_UID:-${SUDO_UID:-}}
if [ -n "$owner_uid" ]; then
    home=$(getent passwd "$owner_uid" 2>/dev/null | cut -d: -f6 || true)
    if [ -n "$home" ] && [ -d "$home" ]; then
        rm -f "$home/.config/autostart/org.openparsec.Desktop.desktop" \
              "$home/.config/autostart/open-parsec-session.desktop"
    fi
fi

printf 'Application removed. /etc/openparsec was preserved.\n'
if [ -d /run/systemd/system ]; then
    printf 'In your user session, stop the helper and remove its startup entry:\n'
    printf 'systemctl --user disable --now open-parsec-session.service\n'
    printf 'rm -f ~/.config/autostart/org.openparsec.Desktop.desktop\n'
else
    printf 'Settings and saved configuration remain in ~/.config/openparsec and /etc/openparsec.\n'
fi
