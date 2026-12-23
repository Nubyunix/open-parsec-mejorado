# Installation

Open Parsec mejorado se instala con systemd (Ubuntu 24.04-26.x, Arch Linux) o runit (Void Linux). Todos los metodos instalan el host bajo `/opt/open-parsec`, los helpers en `/usr/libexec` y la integracion de escritorio; no modifican drivers, Secure Boot ni el login automatico.

El host sigue el ciclo de vida de la ventana: **el servicio `open-parsecd` y el helper de sesion se inician al abrir Open Parsec y se detienen al cerrarla** (boton X, **Salir** o SIGTERM). Minimizar la ventana (boton del header, atajo del escritorio o bandeja) solo la oculta y **no** detiene el host. En compositores que no soportan minimizar (niri, MangoWC, dwl) la ventana se oculta y se restaura desde la bandeja o abriendo Open Parsec de nuevo. La instalacion no habilita unidades para el arranque ni crea autostart; en runit el servicio queda enlazado en `/var/service/open-parsecd` con el archivo `down`, supervisado pero detenido. Al abrir la app se inicia solo para esa sesion.

Las resoluciones elegidas se aplican como modos temporales del escritorio, nunca persistentes. La ultima resolucion confirmada de cada pantalla se guarda en `~/.config/openparsec/display-modes.json` y se vuelve a proponer al abrir la app; la configuracion de arranque del escritorio no se toca. Si se revierte o vence la confirmacion de 15 s, se recuerda el modo anterior para no volver a proponer el rechazado.

Backends de pantalla segun el escritorio:

- GNOME y niri: Mutter DisplayConfig (D-Bus).
- KDE Plasma (X11/Wayland): `kscreen-doctor` (KScreen).
- Compositores wlroots (MangoWC, labwc, Umbriel, sway, etc.): `wlr-randr`.
- Gestores X11 (i3, MATE, JWM, Openbox, LXQt, IceWM): `xrandr`.

Las resoluciones personalizadas por EDID solo estan disponibles en GNOME y niri (Mutter DisplayConfig).

El color de acento incluye la opcion **Fondo de pantalla (Matugen)** ademas de los cinco temas fijos. Cuando esta activa, la interfaz toma los colores de la paleta Material You generada desde el fondo por iNiR (`~/.local/state/quickshell/user/generated/app-palette.json` o `colors.json`) o por matugen (salidas configuradas en `~/.config/matugen` y `colors.json`/`palette.json` habituales) y se actualiza en vivo cuando cambia el fondo. La eleccion se guarda en `~/.config/openparsec/ui.json`.

## AppImage (amd64)

1. Descarga `open-parsec-0.2.0-x86_64.AppImage` y su `.sha256` desde la pagina de Releases.
2. Verifica y ejecuta desde una terminal:

```sh
sha256sum -c open-parsec-0.2.0-x86_64.AppImage.sha256
chmod +x open-parsec-0.2.0-x86_64.AppImage
./open-parsec-0.2.0-x86_64.AppImage --install
sudo open-parsec-login --install
```

La AppImage incluye los binarios del host, la interfaz GTK, los helpers y el instalador de la integracion del sistema. Al ejecutarla sin argumentos abre la interfaz; si el host todavia no esta instalado, pide permisos de administrador e instala la misma integracion que el archivo `.tar.gz` (systemd o runit, polkit, regla polkit y lanzador). `--install` hace esa instalacion o actualizacion de forma explicita y deja el servicio sin habilitar para el arranque; en una actualizacion solo reinicia el host si ya estaba corriendo. `--uninstall` quita los archivos del programa y la integracion del servicio, pero conserva `/etc/openparsec` y `~/.config/openparsec`.

Usa la Python 3 con GTK 3/PyGObject y `libayatana-appindicator3` de la distribucion (Ubuntu: `python3-gi gir1.2-gtk-3.0 libayatana-appindicator3-1`; Arch: `python-gobject gtk3 libayatana-appindicator`; Void: `python3-gobject gtk+3 libayatana-appindicator`). Para cambiar modos de pantalla fuera de GNOME/niri tambien hacen falta `wlr-randr` (wlroots) o `xrandr` (X11); KDE usa `kscreen-doctor` (`libkscreen-bin`). La linea de comandos tambien se puede usar desde la AppImage, por ejemplo `./open-parsec-0.2.0-x86_64.AppImage doctor` o `--version`. No existe modo `--background`: abrir la app muestra la ventana e inicia el host, y cerrarla lo detiene. Minimizar solo oculta la ventana; elegi **Mostrar Open Parsec** en la bandeja o volve a abrir la app para restaurarla.

## Paquete `.deb` (Ubuntu 24.04-26.x, amd64)

Descarga `open-parsec_0.2.0_amd64.deb` y su `.sha256` desde Releases:

```sh
sha256sum -c open-parsec_0.2.0_amd64.deb.sha256
sudo apt install ./open-parsec_0.2.0_amd64.deb
sudo open-parsec-login --install
```

El paquete instala dependencias de Ubuntu, los binarios, la interfaz, los helpers, la unidad `open-parsecd.service`, la unidad legacy de usuario `open-parsec-session.service` (solo para poder detenerla si existia) y la regla polkit para el primer usuario regular. El `postinst` deshabilita `open-parsecd.service` y solo lo reinicia en una actualizacion si ya estaba activo; no lo inicia. `open-parsec-login --install` guarda la sesion y reinicia el host solo si estaba corriendo.

Despues abri **Open Parsec** desde el menu de aplicaciones. Al abrirse se limpian los autostart antiguos (`~/.config/autostart/org.openparsec.Desktop.desktop` y `open-parsec-session.desktop`) y se deshabilita la unidad legacy `open-parsec-session.service` de tu usuario. Tambien podes ejecutar `python3 /opt/open-parsec/scripts/setup-desktop.py` como tu usuario para hacer esa limpieza sin abrir la app.

## Arch Linux (systemd)

El `PKGBUILD` esta en `packaging/arch/` y compila los binarios desde el source tarball publicado en Releases. Necesita `rust` (provee `cargo`) y las dependencias de runtime declaradas en el propio `PKGBUILD`.

```sh
sudo pacman -S --needed base-devel git
git clone https://github.com/Nubyunix/open-parsec-mejorado.git
cd open-parsec-mejorado/packaging/arch
makepkg -si
sudo open-parsec-login --install
```

El paquete instala las unidades en `/usr/lib/systemd/system` y `/usr/lib/systemd/user`, crea `/etc/openparsec/settings.env` y `session.env`, e instala la regla polkit del usuario que lo instalo. `post_install` deshabilita `open-parsecd.service`; `post_upgrade` lo deshabilita y solo lo reinicia si estaba activo. Abri **Open Parsec** desde el menu para iniciar el host: se detiene al cerrar la ventana. Para actualizar, volve a construir el paquete; tus ajustes en `/etc/openparsec` se conservan.

Tambien podes usar `./install.sh` desde el archivo `.tar.gz` o un checkout: instala las dependencias con `pacman`, compila si hace falta y configura todo.

## Void Linux (runit, glibc o musl)

El template para `xbps-src` esta en `packaging/void/open-parsec/` (`template`, `INSTALL`, `REMOVE`, `INSTALL.msg` y `files/open-parsecd/`). Compila desde el source tarball de Releases con `build_helper="rust"`; funciona tanto en Void glibc como en Void musl (compilando localmente, nunca usando binarios glibc de Ubuntu).

El paquete instala `/etc/sv/open-parsecd` con `run` y `log/run` y el archivo `down`. El `INSTALL` de runtime crea `/etc/openparsec`, la regla polkit y el enlace `/var/service/open-parsecd`; el archivo `down` hace que runsv lo mantenga detenido al arrancar. En una actualizacion solo ejecuta `sv restart open-parsecd` si el servicio ya estaba corriendo; nunca lo inicia. `REMOVE` lo detiene, quita el enlace y limpia la regla polkit sin borrar `/etc/openparsec`.

Con un checkout de `void-packages`:

```sh
cp -r /ruta/a/open-parsec-mejorado/packaging/void/open-parsec void-packages/srcpkgs/open-parsec
cd void-packages
./xbps-src pkg open-parsec
sudo xbps-install --repository=hostdir/binpkgs open-parsec
sudo open-parsec-login --install
```

El template usa como `distfiles` el source tarball de la release `v0.2.0-mejorado8`, por lo que el primer build necesita red. Abri **Open Parsec** desde el menu: la app inicia el servicio runit mientras la ventana esta abierta y lo detiene con `sv down` al cerrarla. El log queda en `/var/log/open-parsecd/current`.

Tambien podes usar `./install.sh` desde el `.tar.gz` (en musl reconstruye con `cargo` automaticamente) o desde el checkout.

## Archivo `.tar.gz`

Descarga `open-parsec-0.2.0-linux-x86_64.tar.gz` y su `.sha256` desde Releases, verifica y extrae:

```sh
sha256sum -c open-parsec-0.2.0-linux-x86_64.tar.gz.sha256
tar -xzf open-parsec-0.2.0-linux-x86_64.tar.gz
cd open-parsec-0.2.0-mejorado8
./install.sh
```

El checksum detecta corrupcion; no autentica al publicador por si solo. Usa el numero de version del archivo que descargaste.

El instalador corre con tu usuario de escritorio normal, pide sudo, instala dependencias de runtime, instala la aplicacion y los helpers, y te pide iniciar sesion en Parsec. En Ubuntu y Arch los binarios del archivo no necesitan compilador; en Void musl (o si los binarios no son compatibles) compila con Cargo, que debe estar instalado. El host no arranca en el boot ni se deja habilitado: inicia al abrir Open Parsec y se detiene al cerrar la ventana. `./install.sh --check` valida los prerrequisitos basicos sin cambiar nada.

## Source checkout

Instala Rust estable desde https://rustup.rs, clona este repositorio y ejecuta `./install.sh`. El instalador compila los binarios que falten e instala las dependencias de runtime segun la distribucion (Ubuntu con `apt`, Arch con `pacman`, Void con `xbps-install`). En Void musl siempre se compila desde fuente.

## Requirements and limits

- El instalador automatico soporta Ubuntu 24.04-26.x, Arch Linux y Void Linux, x86_64, con sesion grafica y systemd o runit. Otras distribuciones requieren instalacion manual.
- Hace falta un driver de GPU compatible, runtime de Vulkan y encoder por hardware. El instalador no reemplaza drivers.
- El host solo acepta conexiones mientras Open Parsec esta abierto; minimizar no lo detiene, pero cerrar la ventana si. Para acceso desatendido hay que dejar la app abierta (por ejemplo, tras habilitar el login automatico, abrir Open Parsec despues de cada arranque).
- Los cambios de resolucion dependen de un modo soportado por el monitor y del backend del escritorio (Mutter en GNOME/niri, KScreen en KDE, `wlr-randr` en wlroots, `xrandr` en X11). Se aplican como modos temporales y se recuerdan en `~/.config/openparsec/display-modes.json` para la proxima apertura de la app. Los EDID personalizados quedan fuera de la instalacion estandar, solo estan disponibles en GNOME/niri y siguen sujetos a kernel lockdown.
- Se requiere acceso a Internet y una cuenta de Parsec para la senalizacion. La compatibilidad de clientes y la captura dependen del hardware y del escritorio.
- El login automatico del escritorio es opcional y lo debe habilitar el usuario. El instalador nunca quita la proteccion de login.
- `openparsec-clipboard.service` no se incluye en este fork: en runit (o si la unidad no existe) el interruptor de portapapeles queda inactivo y la interfaz lo informa.
- La bandeja del sistema necesita `libayatana-appindicator3` o `libappindicator3`; si no estan disponibles, en X11 se usa `Gtk.StatusIcon` y en Wayland la app sigue funcionando sin icono de bandeja.
- No hay garantias para todas las versiones de distribucion o GPUs; la instalacion en maquina limpia y el streaming real necesitan pruebas de release.

## Troubleshooting

```sh
/usr/libexec/openparsec-service status
/usr/libexec/openparsec-service logs recent
open-parsec doctor
```

En systemd: `systemctl status open-parsecd.service`, `systemctl --user status open-parsec-session.service` y `journalctl -u open-parsecd.service -b`. En runit: `sv status open-parsecd` y `tail -n 200 /var/log/open-parsecd/current`. Si el servicio aparece detenido y la ventana esta cerrada, es el comportamiento esperado: abri Open Parsec para iniciarlo. `/usr/libexec/openparsec-service start|stop|restart` permite controlarlo a mano para diagnostico (en runit `stop` ejecuta `sv down`; `start` lo inicia aunque la ventana este cerrada).

Si expira la autenticacion, ejecuta de nuevo `sudo open-parsec-login --install`; si el host esta corriendo se reinicia con la sesion nueva, y si esta detenido solo se guarda la sesion. El icono de bandeja existe mientras la ventana de Open Parsec esta abierta. Nunca compartas `/etc/openparsec/session.env`.

## Uninstall

Desde el archivo extraido o el checkout:

```sh
sudo sh scripts/uninstall-openparsec.sh
# o, si ya esta instalado:
sudo sh /opt/open-parsec/scripts/uninstall-openparsec.sh
```

El script desinstala el servicio en systemd o runit y quita los archivos del programa, las unidades instaladas, los helpers y la regla polkit, pero conserva `/etc/openparsec` y `~/.config/openparsec`. Tambien borra los autostart antiguos del usuario que invoco sudo/pkexec; si otro usuario tenia el autostart viejo, pedile que ejecute `python3 /opt/open-parsec/scripts/setup-desktop.py` antes de desinstalar o borra a mano `~/.config/autostart/org.openparsec.Desktop.desktop`. Si usaste un paquete de la distribucion, desinstalalo con `sudo apt remove open-parsec`, `sudo pacman -R open-parsec` o `sudo xbps-remove open-parsec`; el paquete tambien limpia su integracion y conserva la configuracion. Borra `/etc/openparsec` y `~/.config/openparsec` por separado solo si queres eliminar ajustes y el token de sesion local. Desinstalar no revoca la sesion de Parsec en forma remota.

Para una instalacion por AppImage, `./open-parsec-0.2.0-x86_64.AppImage --uninstall` quita los archivos del programa y la integracion del servicio conservando la misma configuracion y tokens.
