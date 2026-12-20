#!/bin/sh
# Interactive installer for an extracted Linux x86_64 release or source checkout.
# Supports Ubuntu 24.04-26.x (apt/systemd), Arch Linux (pacman/systemd) and
# Void Linux (xbps/runit).
set -eu
cd "$(dirname "$0")"
case "${1:-}" in --check) check=1;; '') check=0;; *) echo 'Usage: ./install.sh [--check]' >&2; exit 2;; esac
[ "$(id -u)" != 0 ] || { echo 'Run this as your normal desktop user, not with sudo.' >&2; exit 2; }
[ "$(uname -s)" = Linux ] && [ "$(uname -m)" = x86_64 ] || { echo 'This installer supports Linux x86_64 only.' >&2; exit 2; }

. /etc/os-release
ID=${ID:-}
VERSION_ID=${VERSION_ID:-}
case "$ID" in
    ubuntu)
        case "$VERSION_ID" in
            24.*|25.*|26.*) ;;
            *) echo 'This installer supports Ubuntu 24.04 or later (24-26).' >&2; exit 2;;
        esac
        distro=ubuntu
        pkgmgr=apt-get
        ;;
    arch)
        distro=arch
        pkgmgr=pacman
        ;;
    void)
        distro=void
        pkgmgr=xbps-install
        ;;
    *)
        echo 'Supported distributions: Ubuntu 24.04-26.x, Arch Linux and Void Linux.' >&2
        exit 2
        ;;
esac

init=""
if [ -d /run/systemd/system ]; then
    init=systemd
elif command -v sv >/dev/null 2>&1; then
    init=runit
fi
[ -n "$init" ] || { echo 'No supported service manager found (systemd or runit).' >&2; exit 2; }

for cmd in sudo python3 "$pkgmgr"; do
    command -v "$cmd" >/dev/null || { echo "Missing required command: $cmd" >&2; exit 2; }
done
if [ "$init" = systemd ]; then
    command -v systemctl >/dev/null || { echo 'Missing required command: systemctl' >&2; exit 2; }
else
    command -v sv >/dev/null || { echo 'Missing required command: sv' >&2; exit 2; }
fi

binaries_ok() {
    [ -x bin/open-parsecd ] && [ -x bin/open-parsec-probe ] || return 1
    # Release binaries are linked against glibc; musl systems must build locally.
    if [ -e /lib/ld-musl-x86_64.so.1 ]; then return 1; fi
    if command -v ldd >/dev/null 2>&1 && ldd --version 2>&1 | grep -qi musl; then return 1; fi
    if command -v timeout >/dev/null 2>&1; then
        timeout 10 bin/open-parsec-probe >/dev/null 2>&1
    else
        bin/open-parsec-probe >/dev/null 2>&1
    fi
}

if [ "$check" = 1 ]; then
    echo "Platform: $PRETTY_NAME / $(uname -m) / $init"
    if binaries_ok; then
        echo 'Release binaries: available'
    elif [ -x bin/open-parsecd ] && [ -x bin/open-parsec-probe ]; then
        echo 'Release binaries: not usable on this system; Rust is required to rebuild them'
    else
        echo 'Source checkout: Cargo is required to build the host'
    fi
    echo 'Preflight passed. No changes made.'
    exit 0
fi

[ -n "${DBUS_SESSION_BUS_ADDRESS:-}" ] || { echo 'Run from a terminal in your graphical desktop session.' >&2; exit 2; }
printf '\nOpen Parsec setup\nDependencies, application launcher and automatic hosting will be installed.\nThe active local installer account can apply settings, change display modes and restart hosting without a password via polkit.\nDrivers, display modes and desktop automatic login are not changed.\n\n'
sudo -v

case "$distro" in
    ubuntu)
        sudo apt-get update
        sudo apt-get install -y python3 pkexec polkitd python3-gi gir1.2-gtk-3.0 \
            libayatana-appindicator3-1 desktop-file-utils libvulkan1 libegl1 libgbm1 \
            libpulse0 libopus0 libssl3t64 ca-certificates xterm
        ;;
    arch)
        sudo pacman -S --needed --noconfirm polkit python python-gobject gtk3 \
            libayatana-appindicator desktop-file-utils vulkan-icd-loader libglvnd \
            mesa libpulse opus openssl libdrm ca-certificates xterm
        ;;
    void)
        sudo xbps-install -Sy polkit python3 python3-gobject gtk+3 \
            libayatana-appindicator desktop-file-utils vulkan-loader mesa libglvnd \
            libpulseaudio opus openssl libdrm ca-certificates xterm dbus
        ;;
esac

if ! binaries_ok; then
    if ! command -v cargo >/dev/null 2>&1; then
        case "$distro" in
            ubuntu)
                echo 'Install Rust with https://rustup.rs, then run ./install.sh again. Release archives include binaries and do not need Rust.' >&2
                exit 2
                ;;
            arch)
                sudo pacman -S --needed --noconfirm base-devel rust
                ;;
            void)
                sudo xbps-install -Sy base-devel cargo pkgconf
                ;;
        esac
    fi
    command -v cargo >/dev/null 2>&1 || { echo 'Cargo is still missing; install Rust and retry.' >&2; exit 2; }
    case "$distro" in
        ubuntu) sudo apt-get install -y build-essential pkg-config ;;
        arch) sudo pacman -S --needed --noconfirm base-devel ;;
        void) sudo xbps-install -Sy base-devel pkgconf ;;
    esac
    if [ -e /lib/ld-musl-x86_64.so.1 ] || (command -v ldd >/dev/null 2>&1 && ldd --version 2>&1 | grep -qi musl); then
        echo 'musl libc detected: building Open Parsec from source...'
    else
        echo 'Building Open Parsec from source...'
    fi
    sh scripts/build-openparsec.sh release
fi

sudo sh scripts/install-openparsec.sh

if [ "$init" = systemd ]; then
    systemctl --user daemon-reload
    systemctl --user enable open-parsec-session.service
    systemctl --user restart open-parsec-session.service
fi
python3 /opt/open-parsec/scripts/setup-desktop.py
if [ "$init" != systemd ]; then
    # No user service manager on runit: start the session helper for this login.
    if command -v setsid >/dev/null 2>&1; then
        setsid /opt/open-parsec/bin/open-parsecd session </dev/null >/dev/null 2>&1 &
    else
        /opt/open-parsec/bin/open-parsecd session </dev/null >/dev/null 2>&1 &
    fi
fi

printf '\nSign in to your Parsec account. Credentials are entered only in this terminal.\n'
sudo /usr/bin/open-parsec-login --install
sudo /usr/libexec/openparsec-service enable
sudo /usr/libexec/openparsec-service start
printf '\nSetup complete. Hosting starts at boot; the panel indicator starts at desktop login.\nFor unattended desktop access, enable automatic login in your desktop settings.\n'
python3 /opt/open-parsec/apps/control/desktop_app.py --background >/dev/null 2>&1 &
