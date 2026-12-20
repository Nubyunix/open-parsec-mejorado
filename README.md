# Open Parsec for Linux

> **Versión modificada (fork no oficial).** Basada en Open Parsec 0.2.0 de [cottarts/Open-Parsec-for-Linux](https://github.com/cottarts/Open-Parsec-for-Linux). Agrega soporte para niri/Wayland (conectores `HDMI-A-1`/`HDMI-A-2`), interfaz en español, aprobación de invitados con notificaciones y avisos con foto de perfil de Parsec, permisos de entrada, límites de códec H.264, correcciones de NVENC, salida dual y empaquetado `.deb`, AppImage, Arch Linux y Void Linux (systemd/runit). Licencia MIT: ver `LICENSE` y `UPSTREAM.md`.

A Linux host compatible with Parsec clients, based on [Lowlat](https://github.com/nomi-san/lowlat).
See [release notes](RELEASE-NOTES.md) for per-display controls, connector requirements, Polkit permissions and known limitations.

## Features

- Linux hosting with DRM/Vulkan capture and hardware H.264/HEVC encoding.
- Local computer card and live host status.
- Connected client list and session disconnection.
- Host name, codec, encoder, frame rate, bitrate and default display settings.
- GNOME panel indicator that remains active when the window is closed.
- GNOME Mutter resolution switching and remembered DING desktop file positions.

The host uses Parsec services. Other computers, friends and outgoing connections remain available in the official Parsec client. No mock computers are displayed. PipeWire capture, AV1 and special DING icons are not supported in this version.

## Quick install

### Paquete `.deb` (Ubuntu 24.04–26.x, amd64)

Descargá el `.deb` y su `.sha256` desde la página de Releases de este fork, y luego:

```sh
sha256sum -c open-parsec_0.2.0-mejorado3_amd64.deb.sha256
sudo apt install ./open-parsec_0.2.0-mejorado3_amd64.deb
sudo open-parsec-login --install
systemctl --user daemon-reload && systemctl --user enable --now open-parsec-session.service
python3 /opt/open-parsec/scripts/setup-desktop.py
```

### AppImage (amd64)

Descargá `open-parsec-0.2.0-mejorado3-x86_64.AppImage` y su `.sha256` desde la página de Releases de este fork. La AppImage incluye los binarios del host, la interfaz GTK, los helpers y el instalador de integración:

```sh
sha256sum -c open-parsec-0.2.0-mejorado3-x86_64.AppImage.sha256
chmod +x open-parsec-0.2.0-mejorado3-x86_64.AppImage
./open-parsec-0.2.0-mejorado3-x86_64.AppImage --install
sudo open-parsec-login --install
python3 /opt/open-parsec/scripts/setup-desktop.py
# En systemd además:
systemctl --user daemon-reload && systemctl --user enable --now open-parsec-session.service
```

Después abrí la AppImage (o el lanzador **Open Parsec** del menú) para usar la interfaz. La primera vez que se ejecuta sin una instalación previa, la AppImage pide permisos de administrador e instala la integración del sistema (servicio `open-parsecd` en systemd o runit, regla polkit, lanzador y autostart). Para actualizar la integración, ejecutá de nuevo `--install`; para quitarla sin borrar configuración ni tokens, `--uninstall`. `--background` inicia solo el indicador y `--help` muestra los comandos disponibles.

Requiere Python 3 con PyGObject/GTK 3 y `libayatana-appindicator3` del sistema (en Ubuntu: `python3-gi gir1.2-gtk-3.0 libayatana-appindicator3-1`; en Arch: `python-gobject gtk3 libayatana-appindicator`; en Void: `python3-gobject gtk+3 libayatana-appindicator`). También podés usar la línea de comandos desde la AppImage: `./open-parsec-0.2.0-mejorado3-x86_64.AppImage doctor`.

### Arch Linux (systemd)

El `PKGBUILD` está en `packaging/arch/` y compila el host desde el source tarball de la release (requiere `rust`, que provee `cargo`):

```sh
cd packaging/arch
makepkg -si
sudo open-parsec-login --install
systemctl --user daemon-reload && systemctl --user enable --now open-parsec-session.service
python3 /opt/open-parsec/scripts/setup-desktop.py
```

### Void Linux (runit, glibc o musl)

El template para `xbps-src` está en `packaging/void/open-parsec/`. Copialo a `void-packages/srcpkgs/open-parsec`, compilá con `./xbps-src pkg open-parsec` e instalá con `sudo xbps-install --repository=hostdir/binpkgs open-parsec`. El paquete habilita el servicio runit, crea `/etc/openparsec` y su regla polkit; después ejecutá como usuario:

```sh
python3 /opt/open-parsec/scripts/setup-desktop.py
sudo open-parsec-login --install
```

En runit no hay systemd de usuario: `setup-desktop.py` crea el autostart XDG de `open-parsecd session` (y en niri podés usar `spawn-at-startup "/opt/open-parsec/bin/open-parsecd" "session"`).

### Archivo `.tar.gz`

Download the Linux x86_64 archive from this repository's Releases page, extract it and run:

```sh
./install.sh
```

The guided installer installs dependencies, asks you to sign in to Parsec, and enables automatic hosting plus a background panel indicator. Release archives include binaries, so no compiler is needed on Ubuntu or Arch; Void musl builds with Cargo because the bundled binaries are glibc. The automatic installer supports Ubuntu 24.04–26.x, Arch Linux and Void Linux (systemd or runit); it does not change GPU drivers or desktop login settings.

For verification, source builds, Arch/Void packaging details, troubleshooting and removal, see [Installation](docs/INSTALL.md).

Administrative actions use a sudo terminal. Credentials stay outside the repository. Closing the window keeps the indicator active; quitting the interface leaves the host running.

## Development

```sh
python3 apps/control/desktop_app.py
python3 -m unittest discover -s tests/openparsec
```

Launch the optional web panel with `./open-parsec web --port 47990`. Local access requires the PIN displayed in the terminal. Machine-specific configurations, built binaries and credentials are excluded by `.gitignore`.

## Licenses and attribution

The host and Linux code are MIT-licensed; see [LICENSE](LICENSE) and [UPSTREAM.md](UPSTREAM.md).
The unchanged OpenParsec logo comes from the iPadOS project under GPL-3.0; see [its notice and license](apps/control/assets/NOTICE.md).
The GTK interface independently implements a similar layout; it contains no Swift source.
This project is independent of Parsec/Unity and the iPadOS client maintainers.

Use `python3 apps/control/desktop_app.py --background` for a panel-only launch. Opening the application launcher or choosing Show Open Parsec reveals the window.
