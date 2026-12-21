<div align="center">

<img src="apps/control/assets/openparsec.png" alt="Open Parsec" width="140">

# Open Parsec for Linux

**A Parsec host for Linux with DRM/Vulkan capture, hardware encoding (NVENC) and multi-distro packaging.**

[![License](https://img.shields.io/badge/license-MIT-8A2BE2?style=for-the-badge)](LICENSE)
[![Version](https://img.shields.io/badge/version-0.2.0--mejorado3-8A2BE2?style=for-the-badge)](https://github.com/Nubyunix/open-parsec-mejorado/releases/tag/v0.2.0-mejorado3)
[![Platforms](https://img.shields.io/badge/Ubuntu%20·%20Arch%20·%20Void-8A2BE2?style=for-the-badge)](#-installation)
[![systemd / runit](https://img.shields.io/badge/systemd%20%2F%20runit-compatible-8A2BE2?style=for-the-badge)](#-installation)

[![English](https://img.shields.io/badge/English-8A2BE2?style=for-the-badge&logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCA2MCAzMCI%2BPHJlY3Qgd2lkdGg9IjYwIiBoZWlnaHQ9IjMwIiBmaWxsPSIjMDEyMTY5Ii8%2BPHBhdGggZD0iTTAgMGw2MCAzMG0wLTMwTDAgMzAiIHN0cm9rZT0iI2ZmZiIgc3Ryb2tlLXdpZHRoPSI2Ii8%2BPHBhdGggZD0iTTAgMGw2MCAzMG0wLTMwTDAgMzAiIHN0cm9rZT0iI0M4MTAyRSIgc3Ryb2tlLXdpZHRoPSIyIi8%2BPHBhdGggZD0iTTMwIDB2MzBNMCAxNWg2MCIgc3Ryb2tlPSIjZmZmIiBzdHJva2Utd2lkdGg9IjEwIi8%2BPHBhdGggZD0iTTMwIDB2MzBNMCAxNWg2MCIgc3Ryb2tlPSIjQzgxMDJFIiBzdHJva2Utd2lkdGg9IjYiLz48L3N2Zz4%3D)](README.md) [![Español](https://img.shields.io/badge/Espa%C3%B1ol-8A2BE2?style=for-the-badge&logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCA2MCA0MCI%2BPHJlY3Qgd2lkdGg9IjYwIiBoZWlnaHQ9IjQwIiBmaWxsPSIjQUExNTFCIi8%2BPHJlY3QgeT0iMTAiIHdpZHRoPSI2MCIgaGVpZ2h0PSIyMCIgZmlsbD0iI0YxQkYwMCIvPjwvc3ZnPg%3D%3D)](README.es.md)

[Features](#-features) · [Screenshots](#-screenshots) · [Installation](#-installation) · [Development](#-development) · [License](#-license-and-attribution)

</div>

> **Unofficial fork.** Based on Open Parsec 0.2.0 from [cottarts/Open-Parsec-for-Linux](https://github.com/cottarts/Open-Parsec-for-Linux), itself based on [Lowlat](https://github.com/nomi-san/lowlat). MIT license: see [`LICENSE`](LICENSE) and [`UPSTREAM.md`](UPSTREAM.md).

---

## ✨ Features

- 🖥️ **Linux hosting** with DRM/Vulkan capture and hardware H.264/HEVC encoding (NVENC).
- 🎮 **Multi-display**: two independent streams with per-monitor FPS, bitrate and codec (`HDMI-A-1` / `HDMI-A-2`).
- 🌿 **niri / Wayland** with dual output and mode switching compatible with GNOME/Mutter.
- 🇪🇸 **Spanish UI** (GTK 3) with a live status panel.
- 🔔 **Guest approval**: notifications with the Parsec profile picture and buttons to accept or reject requests.
- 🔐 **Password-free permissions** for the local owner via Polkit (rule `49-openparsec.rules`).
- 🎛️ **Profiles** for FPS, bitrate, codec and dual-screen setups applied in one click.
- 📊 **Live monitor**: NVENC load, encoding latency, network and active streams.
- 🧩 **Multi-distro packaging**: `.deb`, AppImage, Arch Linux (PKGBUILD) and Void Linux (xbps-src).
- ⚙️ **systemd and runit**: `openparsec-service` helper for status, logs, start/stop and enable/disable.
- 🖱️ **System tray**: an indicator that stays active after the window is closed.
- 🎥 **Codecs and limits**: H.264 ceiling, H.264/HEVC selection and NVENC/dual-output fixes.
- 📋 **Clipboard** text-only, owner-only, with clean fallback outside systemd.

Hosts use Parsec services. Other computers, friends and outgoing connections remain available in the official Parsec client. PipeWire capture, AV1 and special DING icons are not supported in this version.

---

## 📸 Screenshots

> GTK 3 interface on niri/Wayland with two monitors (`HDMI-A-1` and `HDMI-A-2`).

<table>
  <tr>
    <td align="center" width="50%">
      <img src="docs/images/dashboard.png" alt="Dashboard" width="100%"><br>
      <sub><b>Dashboard</b> · host status, displays and live performance</sub>
    </td>
    <td align="center" width="50%">
      <img src="docs/images/screens.png" alt="Screens" width="100%"><br>
      <sub><b>Screens</b> · mode, FPS, bitrate and codec per monitor</sub>
    </td>
  </tr>
</table>

---

<table>
  <tr>
    <td align="center" width="50%">
      <img src="docs/images/profiles.png" alt="Profiles" width="100%"><br>
      <sub><b>Profiles</b> · quick FPS, bitrate and dual-screen presets</sub>
    </td>
    <td align="center" width="50%">
      <img src="docs/images/sessions.png" alt="Sessions" width="100%"><br>
      <sub><b>Sessions</b> · connected clients and disconnection</sub>
    </td>
  </tr>
</table>

---

<table>
  <tr>
    <td align="center" width="50%">
      <img src="docs/images/settings.png" alt="Settings" width="100%"><br>
      <sub><b>Settings</b> · language, host, clipboard, account and permissions</sub>
    </td>
    <td align="center" width="50%">
      <img src="docs/images/guest-approval.png" alt="Guest approval" width="100%"><br>
      <sub><b>Guest approval</b> · request with avatar and Parsec profile picture</sub>
    </td>
  </tr>
</table>

---

## 📦 Installation

### `.deb` package (Ubuntu 24.04–26.x, amd64)

Download the `.deb` and its `.sha256` from the [Releases page](https://github.com/Nubyunix/open-parsec-mejorado/releases), then run:

```sh
sha256sum -c open-parsec_0.2.0_amd64.deb.sha256
sudo apt install ./open-parsec_0.2.0_amd64.deb
sudo open-parsec-login --install
systemctl --user daemon-reload && systemctl --user enable --now open-parsec-session.service
python3 /opt/open-parsec/scripts/setup-desktop.py
```

### AppImage (x86_64)

Download `open-parsec-0.2.0-x86_64.AppImage` and its `.sha256` from Releases. It bundles the host binaries, the GTK interface, the helpers and the integration installer:

```sh
sha256sum -c open-parsec-0.2.0-x86_64.AppImage.sha256
chmod +x open-parsec-0.2.0-x86_64.AppImage
./open-parsec-0.2.0-x86_64.AppImage --install
sudo open-parsec-login --install
python3 /opt/open-parsec/scripts/setup-desktop.py
# On systemd, also:
systemctl --user daemon-reload && systemctl --user enable --now open-parsec-session.service
```

Then open the AppImage (or the **Open Parsec** launcher in the menu) to use the interface. The first time it runs without a previous installation it asks for administrator rights and installs the system integration (`open-parsecd` service on systemd or runit, polkit rule, launcher and autostart). To update the integration, run `--install` again; to remove it without deleting settings or tokens, use `--uninstall`. `--background` starts only the indicator and `--help` lists the available commands.

It requires Python 3 with PyGObject/GTK 3 and the system `libayatana-appindicator3`:

| Distro | Packages |
|---|---|
| Ubuntu/Debian | `python3-gi gir1.2-gtk-3.0 libayatana-appindicator3-1` |
| Arch | `python-gobject gtk3 libayatana-appindicator` |
| Void | `python3-gobject gtk+3 libayatana-appindicator` |

You can also use the CLI from the AppImage: `./open-parsec-0.2.0-x86_64.AppImage doctor`.

### Arch Linux (systemd)

The `PKGBUILD` lives in [`packaging/arch/`](packaging/arch/) and builds the host from the release source tarball (requires `rust`, which provides `cargo`):

```sh
cd packaging/arch
makepkg -si
sudo open-parsec-login --install
systemctl --user daemon-reload && systemctl --user enable --now open-parsec-session.service
python3 /opt/open-parsec/scripts/setup-desktop.py
```

### Void Linux (runit, glibc or musl)

The `xbps-src` template lives in [`packaging/void/open-parsec/`](packaging/void/open-parsec/). Copy it to `void-packages/srcpkgs/open-parsec`, build with `./xbps-src pkg open-parsec` and install with `sudo xbps-install --repository=hostdir/binpkgs open-parsec`. The package enables the runit service, creates `/etc/openparsec` and its polkit rule; then run as your user:

```sh
python3 /opt/open-parsec/scripts/setup-desktop.py
sudo open-parsec-login --install
```

On runit there is no user systemd: `setup-desktop.py` creates the XDG autostart entry for `open-parsecd session` (and on niri you can use `spawn-at-startup "/opt/open-parsec/bin/open-parsecd" "session"`).

### `.tar.gz` archive

Download the Linux x86_64 archive from Releases, extract it and run:

```sh
./install.sh
```

The guided installer installs dependencies, asks you to sign in to Parsec and enables automatic hosting plus a background tray indicator. Release archives include binaries, so no compiler is needed on Ubuntu or Arch; Void musl builds with Cargo because the bundled binaries are glibc. The automatic installer supports Ubuntu 24.04–26.x, Arch Linux and Void Linux (systemd or runit); it does not change GPU drivers or desktop login settings.

For verification, source builds, Arch/Void packaging details, troubleshooting and removal, see [Installation](docs/INSTALL.md).

Administrative actions use a `sudo` terminal. Credentials stay outside the repository. Closing the window keeps the indicator active; quitting the interface leaves the host running.

---

## 🛠️ Development

```sh
python3 apps/control/desktop_app.py
python3 -m unittest discover -s tests/openparsec
```

Launch the optional web panel with `./open-parsec web --port 47990`. Local access requires the PIN shown in the terminal. Machine-specific configurations, built binaries and credentials are excluded by `.gitignore`.

To build from source:

```sh
sh scripts/build-openparsec.sh release
```

---

## 📄 License and attribution

The host and Linux code are MIT-licensed; see [`LICENSE`](LICENSE) and [`UPSTREAM.md`](UPSTREAM.md).

The unchanged Open Parsec logo comes from the iPadOS project under GPL-3.0; see [its notice and license](apps/control/assets/NOTICE.md). The GTK interface independently implements a similar layout; it contains no Swift source.

This project is independent of Parsec/Unity and the iPadOS client maintainers.

Use `python3 apps/control/desktop_app.py --background` for a panel-only launch. Opening the application launcher or choosing **Show Open Parsec** reveals the window.
