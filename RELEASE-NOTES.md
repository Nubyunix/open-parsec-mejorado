# Open Parsec mejorado: notas de version

## 0.2.0-mejorado3 (fork no oficial)

Fork no oficial basado en Open Parsec 0.2.0 (ver `UPSTREAM.md` y `LICENSE`, MIT). Esta version agrega:

- **AppImage x86_64** (`open-parsec-0.2.0-mejorado3-x86_64.AppImage`): incluye host, interfaz GTK, helpers e instalador de integracion; `--install`, `--uninstall`, `--background`, `--version`, `--help` y comandos CLI. Usa Python/GTK/AppIndicator del sistema.
- **Arch Linux** (`packaging/arch/PKGBUILD` + `open-parsec.install`): compila con `cargo`/`rust`, instala unidades systemd en `/usr/lib/systemd`, crea la configuracion inicial y la regla polkit, y conserva `/etc/openparsec` al actualizar.
- **Void Linux (glibc y musl)** (`packaging/void/open-parsec/`): template para `xbps-src` con `build_helper="rust"`, scripts runit `run`/`log/run` (svlogd en `/var/log/open-parsecd`), `INSTALL`/`REMOVE` de runtime con enlace en `/var/service` y regla polkit. El source tarball de la release evita dependencias circulares de checksum.
- **Helper de servicio** `openparsec-service` (`/usr/libexec/openparsec-service`) con `status`, `enabled`, `enable`, `disable`, `start`, `stop`, `restart` y `logs [recent|journal] [lines]`; detecta systemd o runit.
- **Interfaz y scripts adaptados a runit**: estado y logs del servicio, terminales alternativos (`xterm`, `alacritty`, `kitty`, `foot`, etc.), autostart XDG del helper de sesion (`open-parsecd session`) y degradacion del portapapeles cuando no hay systemd de usuario.
- **Instalador multi-distro** `install.sh`: Ubuntu 24.04-26.x, Arch Linux y Void Linux, con deteccion de systemd/runit, dependencias por distribucion y compilacion local obligatoria en musl.
- **Notificaciones de invitados y avatares**: aprobacion de invitados (`approve_guests`) con notificaciones y foto de perfil de Parsec, ademas de la interfaz en espanol, soporte niri/Wayland con conectores HDMI-A-1/HDMI-A-2 y correcciones de NVENC/salida dual ya presentes en mejorado2.

Artefactos de la release `v0.2.0-mejorado3`:

- `open-parsec_0.2.0-mejorado3_amd64.deb` + `.sha256`
- `open-parsec-0.2.0-mejorado3-x86_64.AppImage` + `.sha256`
- `open-parsec-0.2.0-mejorado3-linux-x86_64.tar.gz` + `.sha256`
- `open-parsec-0.2.0-mejorado3-source.tar.gz` + `.sha256` (usado por el PKGBUILD de Arch y el template de Void)

Ver `docs/INSTALL.md` para instalacion, requisitos y desinstalacion.

---

# Notas de Open Parsec 0.2.0 (upstream)

## Dual displays and AltGr support

- Stream a second display with separate frame rate, bitrate and codec settings. HEVC on the second stream requires client support.
- Switch between profiles and monitor sessions in the English or French GTK interface.
- Apply settings and manage the service through Polkit from the active local installer account. Applying settings interrupts existing sessions.
- Fix AltGr input from Windows clients. Thanks to @Tanju42 for the diagnosis, patch and tests in [#1](https://github.com/cottarts/Open-Parsec-for-Linux/issues/1).

### Installation and limitations

Download **open-parsec-0.2.0-linux-x86_64.tar.gz** and **SHA256SUMS** together. Use the packaged archive instead of GitHub's automatic source snapshots. See the [installation guide](https://github.com/cottarts/Open-Parsec-for-Linux/blob/v0.2.0/README.md#install).

This experimental build targets Ubuntu x86_64 with GNOME. The two display controls assume DP-1 and HDMI-A-1 (HDMI-1 in Mutter). Use the single-screen profile on other layouts. Custom modes require driver support and reset on reboot. Intentional left Ctrl + right Alt can be interpreted as AltGr. The package combines the dual-display changes with the previous release's owner-only defaults. A complete remote session with this rebuilt package has not been independently verified.

For upgrades, keep local access available. Back up your settings, rerun the installer, then open Displays and apply your settings. Existing systemd overrides can take precedence over the installed service. The [previous release](https://github.com/cottarts/Open-Parsec-for-Linux/releases/tag/v0.1.1) remains available.
