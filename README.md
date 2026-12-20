# Open Parsec for Linux

> **Versión modificada (fork no oficial).** Basada en Open Parsec 0.2.0 de [cottarts/Open-Parsec-for-Linux](https://github.com/cottarts/Open-Parsec-for-Linux). Agrega soporte para niri/Wayland (conectores `HDMI-A-1`/`HDMI-A-2`), interfaz en español, aprobación de invitados con notificaciones y avisos con foto de perfil de Parsec, permisos de entrada, límites de códec H.264, correcciones de NVENC y salida dual. Licencia MIT: ver `LICENSE` y `UPSTREAM.md`.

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
sha256sum -c open-parsec_0.2.0-mejorado2_amd64.deb.sha256
sudo apt install ./open-parsec_0.2.0-mejorado2_amd64.deb
sudo open-parsec-login --install
systemctl --user daemon-reload && systemctl --user enable --now open-parsec-session.service
python3 /opt/open-parsec/scripts/setup-desktop.py
```

### Archivo `.tar.gz`

Download the Linux x86_64 archive from this repository's Releases page, extract it and run:

```sh
./install.sh
```

The guided installer installs dependencies, asks you to sign in to Parsec, and enables automatic hosting plus a background panel indicator. Release archives include binaries, so no compiler is needed. The automatic installer targets Ubuntu 24.04–26.x; it is experimental and does not change GPU drivers or desktop login settings.

For verification, source builds, troubleshooting and removal, see [Installation](docs/INSTALL.md).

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
