<div align="center">

<img src="apps/control/assets/openparsec.png" alt="Open Parsec" width="140">

# Open Parsec para Linux

**Host de Parsec para Linux con captura DRM/Vulkan, codificación por hardware (NVENC) y soporte multi-distribución.**

[![Licencia](https://img.shields.io/badge/licencia-MIT-8A2BE2?style=for-the-badge)](LICENSE)
[![Versión](https://img.shields.io/badge/versión-0.2.0--mejorado8-8A2BE2?style=for-the-badge)](https://github.com/Nubyunix/open-parsec-mejorado/releases/tag/v0.2.0-mejorado8)
[![Plataformas](https://img.shields.io/badge/Ubuntu%20·%20Arch%20·%20Void-8A2BE2?style=for-the-badge)](#-instalación)
[![Systemd / runit](https://img.shields.io/badge/systemd%20%2F%20runit-compatible-8A2BE2?style=for-the-badge)](#-instalación)

[![English](https://img.shields.io/badge/English-8A2BE2?style=for-the-badge&logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCA2MCAzMCI%2BPHJlY3Qgd2lkdGg9IjYwIiBoZWlnaHQ9IjMwIiBmaWxsPSIjMDEyMTY5Ii8%2BPHBhdGggZD0iTTAgMGw2MCAzMG0wLTMwTDAgMzAiIHN0cm9rZT0iI2ZmZiIgc3Ryb2tlLXdpZHRoPSI2Ii8%2BPHBhdGggZD0iTTAgMGw2MCAzMG0wLTMwTDAgMzAiIHN0cm9rZT0iI0M4MTAyRSIgc3Ryb2tlLXdpZHRoPSIyIi8%2BPHBhdGggZD0iTTMwIDB2MzBNMCAxNWg2MCIgc3Ryb2tlPSIjZmZmIiBzdHJva2Utd2lkdGg9IjEwIi8%2BPHBhdGggZD0iTTMwIDB2MzBNMCAxNWg2MCIgc3Ryb2tlPSIjQzgxMDJFIiBzdHJva2Utd2lkdGg9IjYiLz48L3N2Zz4%3D)](README.md) [![Español](https://img.shields.io/badge/Espa%C3%B1ol-8A2BE2?style=for-the-badge&logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCA2MCA0MCI%2BPHJlY3Qgd2lkdGg9IjYwIiBoZWlnaHQ9IjQwIiBmaWxsPSIjQUExNTFCIi8%2BPHJlY3QgeT0iMTAiIHdpZHRoPSI2MCIgaGVpZ2h0PSIyMCIgZmlsbD0iI0YxQkYwMCIvPjwvc3ZnPg%3D%3D)](README.es.md)

[Características](#-características) · [Capturas](#-capturas) · [Instalación](#-instalación) · [Desarrollo](#-desarrollo) · [Licencia](#-licencia-y-atribución)

</div>

> **Fork no oficial.** Basado en Open Parsec 0.2.0 de [cottarts/Open-Parsec-for-Linux](https://github.com/cottarts/Open-Parsec-for-Linux), a su vez basado en [Lowlat](https://github.com/nomi-san/lowlat). Licencia MIT: ver [`LICENSE`](LICENSE) y [`UPSTREAM.md`](UPSTREAM.md).
>
> **Hecho con ayuda de IA (y un poco de ayuda humana).** Las mejoras sobre el original (rediseño de la interfaz, perfiles, modos de pantalla, tema con el wallpaper/Matugen, empaquetado y documentación) se desarrollaron con ayuda de inteligencia artificial y algo de colaboración humana.

---

## ✨ Características

- 🖥️ **Hosting en Linux** con captura DRM/Vulkan y codificación por hardware H.264/HEVC (NVENC).
- 🎮 **Multi-pantalla**: dos streams independientes con FPS, bitrate y códec por monitor (`HDMI-A-1` / `HDMI-A-2`).
- 🌿 **Multi-escritorio**: GNOME y niri (Mutter DisplayConfig), KDE Plasma (KScreen), compositores wlroots como MangoWC, labwc, Umbriel y sway (`wlr-randr`), y gestores de ventanas X11 como i3, MATE, JWM, Openbox, LXQt e IceWM (`xrandr`), con salida dual y cambio temporal de modos.
- 🎨 **Interfaz GTK 3** en inglés, español y francés: barra lateral de control a la izquierda con dock del host, pill de estado, botón de encendido, perfiles rápidos y cinco colores de acento (violeta, azul, esmeralda, ámbar, rosa) más **Fondo de pantalla (Matugen)**, que sigue la paleta Material You que iNiR o matugen generan a partir del fondo de pantalla y se actualiza en vivo cuando cambia el fondo. Se guarda en `~/.config/openparsec/ui.json`.
- 🔔 **Aprobación de invitados**: notificaciones con foto de perfil de Parsec y botones para aceptar o rechazar solicitudes, además de tarjetas de solicitud en Sesiones.
- 🔐 **Permisos sin contraseña** para el dueño local vía Polkit (regla `49-openparsec.rules`).
- 🎛️ **Perfiles** de FPS, bitrate, códec y pantalla dual aplicables con un clic, con badges integrado/personalizado y fila de perfiles rápidos en el panel.
- 📊 **Monitor en vivo**: sparkline de carga NVENC (últimos 80 segundos), latencia de codificación, red y streams activos.
- 👥 **Sesiones**: clientes conectados con pills de rol y estado, permisos de entrada y solicitudes pendientes.
- 🧾 **Visor de registro**: filtro, ocultar líneas repetitivas, seguir, actualizar, copiar al portapapeles y contador de líneas.
- 🧩 **Empaquetado multi-distro**: `.deb`, AppImage, Arch Linux (PKGBUILD) y Void Linux (xbps-src).
- ⚙️ **systemd y runit**: helper `openparsec-service` con estado y logs; el host inicia al abrir Open Parsec y se detiene al cerrar la ventana, nunca al arrancar la PC.
- 🖥️ **Modos de pantalla guardados**: el último modo confirmado por pantalla queda en `~/.config/openparsec/display-modes.json` y se restaura temporalmente al abrir, sin escribir jamás en la configuración de arranque del escritorio. El cambio de modo usa Mutter DisplayConfig en GNOME/niri, KScreen en KDE, `wlr-randr` en compositores wlroots y `xrandr` en X11. Las resoluciones personalizadas por EDID están disponibles en GNOME y niri.
- 🖱️ **Minimizar y bandeja**: el header tiene un botón para minimizar; la ventana también se minimiza desde la bandeja o el atajo del escritorio. Minimizar nunca detiene el host. En compositores sin minimizar (niri, MangoWC, dwl) la ventana se oculta y se restaura desde la bandeja o abriendo Open Parsec de nuevo. La bandeja usa AppIndicator si está disponible, cae a `Gtk.StatusIcon` en X11 y la app sigue funcionando sin icono de bandeja.
- 🎥 **Códecs y límites**: techo H.264, selección H.264/HEVC y correcciones de NVENC/salida dual.
- 📋 **Portapapeles** solo texto, propiedad del dueño, con degradación limpia fuera de systemd.

Los hosts usan los servicios de Parsec. Otras PCs, amigos y conexiones salientes siguen disponibles en el cliente oficial de Parsec. Captura por PipeWire, AV1 e iconos especiales de DING no están soportados en esta versión.

### Compatibilidad de escritorios

| Escritorio / compositor | Backend de pantallas | Herramienta necesaria |
|---|---|---|
| GNOME, niri | Mutter DisplayConfig (D-Bus) | incluida |
| KDE Plasma (X11/Wayland) | KScreen | `kscreen-doctor` (`libkscreen-bin` en Ubuntu, `kscreen` en Arch) |
| MangoWC, labwc, Umbriel, sway (wlroots) | gestión de salidas wlroots | `wlr-randr` |
| i3, MATE, JWM, Openbox, LXQt (X11), IceWM | X11 RandR | `xrandr` (`x11-xserver-utils` en Ubuntu, `xorg-xrandr` en Arch) |

El instalador guiado y los paquetes incluyen `wlr-randr` y `xrandr`; KDE Plasma ya trae `kscreen-doctor`. Minimizar usa el compositor cuando lo soporta (KDE, GNOME, gestores X11) y, si no, oculta la ventana en la bandeja o se reabre desde el lanzador. Cerrar la ventana, elegir **Salir** o enviar SIGTERM detiene el host.

---

## 📸 Capturas

> Interfaz GTK 3 sobre niri/Wayland con dos monitores (`HDMI-A-1` y `HDMI-A-2`).

<table>
  <tr>
    <td align="center" width="50%">
      <img src="docs/images/dashboard.png" alt="Panel" width="100%"><br>
      <sub><b>Panel</b> · estado del host, botón de encendido, perfiles rápidos, pantallas y rendimiento en vivo</sub>
    </td>
    <td align="center" width="50%">
      <img src="docs/images/screens.png" alt="Pantallas" width="100%"><br>
      <sub><b>Pantallas</b> · modo, FPS, bitrate y códec por monitor, resoluciones personalizadas plegables</sub>
    </td>
  </tr>
</table>

---

<table>
  <tr>
    <td align="center" width="50%">
      <img src="docs/images/profiles.png" alt="Perfiles" width="100%"><br>
      <sub><b>Perfiles</b> · preajustes integrados y personalizados en grilla de dos columnas</sub>
    </td>
    <td align="center" width="50%">
      <img src="docs/images/sessions.png" alt="Sesiones" width="100%"><br>
      <sub><b>Sesiones</b> · clientes conectados con pills de rol y estado</sub>
    </td>
  </tr>
</table>

---

<table>
  <tr>
    <td align="center" width="50%">
      <img src="docs/images/settings.png" alt="Ajustes" width="100%"><br>
      <sub><b>Ajustes</b> · idioma, color de acento, host, portapapeles, cuenta y permisos</sub>
    </td>
    <td align="center" width="50%">
      <img src="docs/images/guest-approval.png" alt="Aprobación de invitados" width="100%"><br>
      <sub><b>Aprobación de invitados</b> · solicitud con avatar y foto de perfil de Parsec</sub>
    </td>
  </tr>
</table>

---

<table>
  <tr>
    <td align="center" width="100%">
      <img src="docs/images/accent-emerald.png" alt="Acento esmeralda" width="100%"><br>
      <sub><b>Colores de acento</b> · cinco temas más la paleta del fondo (Matugen), aplicados en vivo y guardados entre sesiones</sub>
    </td>
  </tr>
</table>

---

## 📦 Instalación

### Paquete `.deb` (Ubuntu 24.04–26.x, amd64)

Descargá el `.deb` y su `.sha256` desde la [página de Releases](https://github.com/Nubyunix/open-parsec-mejorado/releases), y luego:

```sh
sha256sum -c open-parsec_0.2.0_amd64.deb.sha256
sudo apt install ./open-parsec_0.2.0_amd64.deb
sudo open-parsec-login --install
```

Después abrí **Open Parsec** desde el menú de aplicaciones: el host inicia al abrir la ventana y se detiene al cerrarla. El servicio no queda habilitado al arranque y la instalación limpia los autostart antiguos.

### AppImage (x86_64)

Descargá `open-parsec-0.2.0-x86_64.AppImage` y su `.sha256` desde Releases. Incluye los binarios del host, la interfaz GTK, los helpers y el instalador de integración:

```sh
sha256sum -c open-parsec-0.2.0-x86_64.AppImage.sha256
chmod +x open-parsec-0.2.0-x86_64.AppImage
./open-parsec-0.2.0-x86_64.AppImage --install
sudo open-parsec-login --install
```

Después abrí la AppImage (o el lanzador **Open Parsec** del menú) para usar la interfaz. La primera vez que se ejecuta sin instalación previa pide permisos de administrador e instala la integración del sistema (servicio `open-parsecd` en systemd o runit, regla polkit y lanzador), dejando el servicio deshabilitado para el arranque. Para actualizar la integración, ejecutá de nuevo `--install`; para quitarla sin borrar configuración ni tokens, `--uninstall`. `--help` muestra los comandos disponibles. El host inicia con la ventana y se detiene al cerrarla.

Requiere Python 3 con PyGObject/GTK 3 y `libayatana-appindicator3` del sistema:

| Distro | Paquetes |
|---|---|
| Ubuntu/Debian | `python3-gi gir1.2-gtk-3.0 libayatana-appindicator3-1` |
| Arch | `python-gobject gtk3 libayatana-appindicator` |
| Void | `python3-gobject gtk+3 libayatana-appindicator` |

Para cambiar modos de pantalla fuera de GNOME/niri, instalá `wlr-randr` (wlroots) o `xrandr` (X11); KDE usa `kscreen-doctor` (`libkscreen-bin`). Minimizar funciona con el botón del header y, en compositores sin minimizar, la ventana se oculta en la bandeja o se reabre desde el lanzador.

También podés usar la CLI desde la AppImage: `./open-parsec-0.2.0-x86_64.AppImage doctor`.

### Arch Linux (systemd)

El `PKGBUILD` está en [`packaging/arch/`](packaging/arch/) y compila el host desde el source tarball de la release (requiere `rust`, que provee `cargo`):

```sh
cd packaging/arch
makepkg -si
sudo open-parsec-login --install
```

Abrí **Open Parsec** desde el menú de aplicaciones para iniciar el host; cerrar la ventana detiene el servicio. El paquete deja la unidad deshabilitada para que no arranque con la PC.

### Void Linux (runit, glibc o musl)

El template para `xbps-src` está en [`packaging/void/open-parsec/`](packaging/void/open-parsec/). Copialo a `void-packages/srcpkgs/open-parsec`, compilá con `./xbps-src pkg open-parsec` e instalá con `sudo xbps-install --repository=hostdir/binpkgs open-parsec`. El paquete enlaza el servicio runit con su archivo `down`, crea `/etc/openparsec` y su regla polkit; después ejecutá como usuario:

```sh
sudo open-parsec-login --install
```

Abrí **Open Parsec** desde el menú de aplicaciones para iniciar el host mientras la ventana esté abierta. El servicio runit queda supervisado en estado down y solo lo inicia la aplicación, así que no corre nada de fondo al arrancar la PC ni al iniciar sesión.

### Archivo `.tar.gz`

Descargá el archivo Linux x86_64 desde Releases, extraelo y ejecutá:

```sh
./install.sh
```

El instalador guiado instala dependencias, pide iniciar sesión en Parsec y deja lista la app y la regla polkit; el hosting arranca solo al abrir Open Parsec y se detiene al cerrarlo. Los archivos de release incluyen binarios, así que no hace falta compilador en Ubuntu ni Arch; Void musl compila con Cargo porque los binarios incluidos son glibc. El instalador automático soporta Ubuntu 24.04–26.x, Arch Linux y Void Linux (systemd o runit); no modifica drivers de GPU ni la configuración de inicio de sesión.

Para verificación, compilación desde fuente, detalles de Arch/Void, solución de problemas y desinstalación, ver [Instalación](docs/INSTALL.md).

Las acciones administrativas usan una terminal con `sudo`. Las credenciales quedan fuera del repositorio. Cerrar la ventana (X), elegir **Salir** o enviar SIGTERM detiene el servicio de host y cierra la aplicación. Minimizar (botón del header, atajo del escritorio o bandeja) solo oculta la ventana y mantiene el host corriendo; restaurá la ventana desde la bandeja o abriendo Open Parsec de nuevo. El último modo de pantalla confirmado por conector se guarda en `~/.config/openparsec/display-modes.json` y se restaura temporalmente al abrir la app; la configuración de arranque nunca se modifica.

---

## 🛠️ Desarrollo

```sh
python3 apps/control/desktop_app.py
python3 -m unittest discover -s tests/openparsec
```

Lanzá el panel web opcional con `./open-parsec web --port 47990`. El acceso local requiere el PIN que muestra la terminal. La configuración por máquina, los binarios compilados y las credenciales están excluidos por `.gitignore`.

Para compilar desde fuente:

```sh
sh scripts/build-openparsec.sh release
```

---

## 📄 Licencia y atribución

El host y el código de Linux son MIT; ver [`LICENSE`](LICENSE) y [`UPSTREAM.md`](UPSTREAM.md).

El logo de Open Parsec sin modificar proviene del proyecto iPadOS bajo GPL-3.0; ver [su aviso y licencia](apps/control/assets/NOTICE.md). La interfaz GTK implementa de forma independiente un diseño similar; no contiene código Swift.

Este proyecto es independiente de Parsec/Unity y de los mantenedores del cliente iPadOS.

Abrir el lanzador de la aplicación inicia el host y muestra la ventana (o la restaura si estaba minimizada); elegir **Mostrar Open Parsec** en la bandeja vuelve a mostrar la ventana. Minimizar no detiene el host.
