<div align="center">

<img src="apps/control/assets/openparsec.png" alt="Open Parsec" width="140">

# Open Parsec for Linux

**A Parsec host for Linux with DRM/Vulkan capture, hardware encoding (NVENC) and multi-distro packaging.**

[![License](https://img.shields.io/badge/license-MIT-8A2BE2?style=for-the-badge)](LICENSE)
[![Version](https://img.shields.io/badge/version-0.2.0--mejorado8-8A2BE2?style=for-the-badge)](https://github.com/Nubyunix/open-parsec-mejorado/releases/tag/v0.2.0-mejorado8)
[![Platforms](https://img.shields.io/badge/Ubuntu%20·%20Arch%20·%20Void-8A2BE2?style=for-the-badge)](#-installation)
[![systemd / runit](https://img.shields.io/badge/systemd%20%2F%20runit-compatible-8A2BE2?style=for-the-badge)](#-installation)

[![English](https://img.shields.io/badge/English-8A2BE2?style=for-the-badge&logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCA2MCAzMCI%2BPHJlY3Qgd2lkdGg9IjYwIiBoZWlnaHQ9IjMwIiBmaWxsPSIjMDEyMTY5Ii8%2BPHBhdGggZD0iTTAgMGw2MCAzMG0wLTMwTDAgMzAiIHN0cm9rZT0iI2ZmZiIgc3Ryb2tlLXdpZHRoPSI2Ii8%2BPHBhdGggZD0iTTAgMGw2MCAzMG0wLTMwTDAgMzAiIHN0cm9rZT0iI0M4MTAyRSIgc3Ryb2tlLXdpZHRoPSIyIi8%2BPHBhdGggZD0iTTMwIDB2MzBNMCAxNWg2MCIgc3Ryb2tlPSIjZmZmIiBzdHJva2Utd2lkdGg9IjEwIi8%2BPHBhdGggZD0iTTMwIDB2MzBNMCAxNWg2MCIgc3Ryb2tlPSIjQzgxMDJFIiBzdHJva2Utd2lkdGg9IjYiLz48L3N2Zz4%3D)](README.md) [![Español](https://img.shields.io/badge/Espa%C3%B1ol-8A2BE2?style=for-the-badge&logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCA2MCA0MCI%2BPHJlY3Qgd2lkdGg9IjYwIiBoZWlnaHQ9IjQwIiBmaWxsPSIjQUExNTFCIi8%2BPHJlY3QgeT0iMTAiIHdpZHRoPSI2MCIgaGVpZ2h0PSIyMCIgZmlsbD0iI0YxQkYwMCIvPjwvc3ZnPg%3D%3D)](README.es.md)

[Features](#-features) · [Screenshots](#-screenshots) · [Installation](#-installation) · [Development](#-development) · [License](#-license-and-attribution)

</div>

> **Unofficial fork.** Based on Open Parsec 0.2.0 from [cottarts/Open-Parsec-for-Linux](https://github.com/cottarts/Open-Parsec-for-Linux), itself based on [Lowlat](https://github.com/nomi-san/lowlat). MIT license: see [`LICENSE`](LICENSE) and [`UPSTREAM.md`](UPSTREAM.md).
>
> **Made with AI assistance (and a bit of human help).** The improvements over upstream (interface redesign, profiles, display modes, wallpaper/Matugen theming, packaging and documentation) were developed with the help of AI and some human collaboration.

---

## ✨ Features

- 🖥️ **Linux hosting** with DRM/Vulkan capture and hardware H.264/HEVC encoding (NVENC).
- 🎮 **Multi-display**: two independent streams with per-monitor FPS, bitrate and codec (`HDMI-A-1` / `HDMI-A-2`).
- 🌿 **Multi-desktop**: GNOME and niri (Mutter DisplayConfig), KDE Plasma (KScreen), wlroots compositors such as MangoWC, labwc, Umbriel and sway (`wlr-randr`), and X11 window managers such as i3, MATE, JWM, Openbox, LXQt and IceWM (`xrandr`), with dual output and temporary mode switching.
- 🎨 **GTK 3 interface** in English, Spanish and French: left-hand control sidebar with host dock, status pill, power button, quick profiles and five accent colors (violet, blue, emerald, amber, rose) plus **Wallpaper (Matugen)**, which follows the Material You palette iNiR or matugen generates from the wallpaper and updates live when the wallpaper changes. Saved in `~/.config/openparsec/ui.json`.
- 🔔 **Guest approval**: notifications with the Parsec profile picture and buttons to accept or reject requests, plus request cards in Sessions.
- 🔐 **Password-free permissions** for the local owner via Polkit (rule `49-openparsec.rules`).
- 🎛️ **Profiles** for FPS, bitrate, codec and dual-screen setups applied in one click, with built-in/custom badges and a quick-profile row on the dashboard.
- 📊 **Live monitor**: NVENC load sparkline (last 80 seconds), encoding latency, network and active streams.
- 👥 **Sessions**: connected clients with role and status pills, input permissions and pending requests.
- 🧾 **Log viewer**: search, hide repetitive lines, follow, refresh, copy to clipboard and line count.
- 🧩 **Multi-distro packaging**: `.deb`, AppImage, Arch Linux (PKGBUILD) and Void Linux (xbps-src).
- ⚙️ **systemd and runit**: `openparsec-service` helper for status and logs; the host starts when Open Parsec opens and stops when the window closes, never at boot.
- 🖥️ **Saved screen modes**: the last confirmed mode per display is kept in `~/.config/openparsec/display-modes.json` and restored temporarily on open, never written to the desktop's boot configuration. Mode switching uses Mutter DisplayConfig on GNOME/niri, KScreen on KDE, `wlr-randr` on wlroots compositors and `xrandr` on X11. Custom EDID resolutions are available on GNOME and niri.
- 🖱️ **Minimize and tray**: the header has a minimize button; the window can also be minimized from the tray or the desktop shortcut. Minimizing never stops the host. On compositors without minimize (niri, MangoWC, dwl) the window hides and is restored from the tray or by opening Open Parsec again. The tray uses AppIndicator when available, falls back to `Gtk.StatusIcon` on X11, and the app keeps working without a tray icon.
- 🎥 **Codecs and limits**: H.264 ceiling, H.264/HEVC selection and NVENC/dual-output fixes.
- 📋 **Clipboard** text-only, owner-only, with clean fallback outside systemd.

Hosts use Parsec services. Other computers, friends and outgoing connections remain available in the official Parsec client. PipeWire capture, AV1 and special DING icons are not supported in this version.

### Desktop compatibility

| Desktop / compositor | Display backend | Required tool |
|---|---|---|
| GNOME, niri | Mutter DisplayConfig (D-Bus) | built in |
| KDE Plasma (X11/Wayland) | KScreen | `kscreen-doctor` (`libkscreen-bin` on Ubuntu, `kscreen` on Arch) |
| MangoWC, labwc, Umbriel, sway (wlroots) | wlroots output management | `wlr-randr` |
| i3, MATE, JWM, Openbox, LXQt (X11), IceWM | X11 RandR | `xrandr` (`x11-xserver-utils` on Ubuntu, `xorg-xrandr` on Arch) |

The guided installer and packages include `wlr-randr` and `xrandr`; KDE Plasma already ships `kscreen-doctor`. Minimizing uses the compositor when supported (KDE, GNOME, X11 window managers) and otherwise hides to the tray or reopens with the launcher. Closing the window, choosing **Quit** or sending SIGTERM stops the host.

---

## 📸 Screenshots

> GTK 3 interface on niri/Wayland with two monitors (`HDMI-A-1` and `HDMI-A-2`).

<table>
  <tr>
    <td align="center" width="50%">
      <img src="docs/images/dashboard.png" alt="Dashboard" width="100%"><br>
      <sub><b>Dashboard</b> · host status, power button, quick profiles, displays and live performance</sub>
    </td>
    <td align="center" width="50%">
      <img src="docs/images/screens.png" alt="Screens" width="100%"><br>
      <sub><b>Screens</b> · mode, FPS, bitrate and codec per monitor, collapsible custom resolutions</sub>
    </td>
  </tr>
</table>

---

<table>
  <tr>
    <td align="center" width="50%">
      <img src="docs/images/profiles.png" alt="Profiles" width="100%"><br>
      <sub><b>Profiles</b> · built-in and custom presets in a two-column grid</sub>
    </td>
    <td align="center" width="50%">
      <img src="docs/images/sessions.png" alt="Sessions" width="100%"><br>
      <sub><b>Sessions</b> · connected clients with role and status pills</sub>
    </td>
  </tr>
</table>

---

<table>
  <tr>
    <td align="center" width="50%">
      <img src="docs/images/settings.png" alt="Settings" width="100%"><br>
      <sub><b>Settings</b> · language, accent color, host, clipboard, account and permissions</sub>
    </td>
    <td align="center" width="50%">
      <img src="docs/images/guest-approval.png" alt="Guest approval" width="100%"><br>
      <sub><b>Guest approval</b> · request with avatar and Parsec profile picture</sub>
    </td>
  </tr>
</table>

---

<table>
  <tr>
    <td align="center" width="100%">
      <img src="docs/images/accent-emerald.png" alt="Emerald accent" width="100%"><br>
      <sub><b>Accent colors</b> · five themes plus the wallpaper palette (Matugen), applied live and saved between sessions</sub>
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
```

Then open **Open Parsec** from the application menu: the host starts when the window opens and stops when it closes. The service is not enabled at boot, and legacy autostart entries are cleaned on install.

### AppImage (x86_64)

Download `open-parsec-0.2.0-x86_64.AppImage` and its `.sha256` from Releases. It bundles the host binaries, the GTK interface, the helpers and the integration installer:

```sh
sha256sum -c open-parsec-0.2.0-x86_64.AppImage.sha256
chmod +x open-parsec-0.2.0-x86_64.AppImage
./open-parsec-0.2.0-x86_64.AppImage --install
sudo open-parsec-login --install
```

Then open the AppImage (or the **Open Parsec** launcher in the menu) to use the interface. The first time it runs without a previous installation it asks for administrator rights and installs the system integration (`open-parsecd` service on systemd or runit, polkit rule and launcher), leaving the service disabled for boot. To update the integration, run `--install` again; to remove it without deleting settings or tokens, use `--uninstall`. `--help` lists the available commands. The host starts with the window and stops when it closes.

It requires Python 3 with PyGObject/GTK 3 and the system `libayatana-appindicator3`:

| Distro | Packages |
|---|---|
| Ubuntu/Debian | `python3-gi gir1.2-gtk-3.0 libayatana-appindicator3-1` |
| Arch | `python-gobject gtk3 libayatana-appindicator` |
| Void | `python3-gobject gtk+3 libayatana-appindicator` |

For display mode switching outside GNOME/niri, install `wlr-randr` (wlroots) or `xrandr` (X11); KDE uses `kscreen-doctor` (`libkscreen-bin`). Minimizing works from the header button, and on compositors without minimize the window hides to the tray or reopens from the launcher.

You can also use the CLI from the AppImage: `./open-parsec-0.2.0-x86_64.AppImage doctor`.

### Arch Linux (systemd)

The `PKGBUILD` lives in [`packaging/arch/`](packaging/arch/) and builds the host from the release source tarball (requires `rust`, which provides `cargo`):

```sh
cd packaging/arch
makepkg -si
sudo open-parsec-login --install
```

Open **Open Parsec** from the application menu to start hosting; closing the window stops the service. The package leaves the unit disabled so it does not start at boot.

### Void Linux (runit, glibc or musl)

The `xbps-src` template lives in [`packaging/void/open-parsec/`](packaging/void/open-parsec/). Copy it to `void-packages/srcpkgs/open-parsec`, build with `./xbps-src pkg open-parsec` and install with `sudo xbps-install --repository=hostdir/binpkgs open-parsec`. The package links the runit service with its `down` file, creates `/etc/openparsec` and its polkit rule; then run as your user:

```sh
sudo open-parsec-login --install
```

Open **Open Parsec** from the application menu to start hosting while the window is open. The runit service stays supervised in the down state and is started only by the app, so nothing runs at boot or at login in the background.

### `.tar.gz` archive

Download the Linux x86_64 archive from Releases, extract it and run:

```sh
./install.sh
```

The guided installer installs dependencies, asks you to sign in to Parsec and sets up the app and polkit rule; hosting starts only when you open Open Parsec and stops when you close it. Release archives include binaries, so no compiler is needed on Ubuntu or Arch; Void musl builds with Cargo because the bundled binaries are glibc. The automatic installer supports Ubuntu 24.04–26.x, Arch Linux and Void Linux (systemd or runit); it does not change GPU drivers or desktop login settings.

For verification, source builds, Arch/Void packaging details, troubleshooting and removal, see [Installation](docs/INSTALL.md).

Administrative actions use a `sudo` terminal. Credentials stay outside the repository. Closing the window (X), choosing **Quit** or sending SIGTERM stops the host service and exits the app. Minimizing (header button, desktop shortcut or tray) only hides the window and keeps the host running; restore it from the tray or by opening Open Parsec again. The last confirmed screen mode per connector is saved in `~/.config/openparsec/display-modes.json` and restored temporarily when the app opens; boot configuration is never modified.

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

Opening the application launcher starts the host and shows the window (or restores it if it was minimized); choosing **Show Open Parsec** from the tray brings the window back. Minimizing does not stop the host.
