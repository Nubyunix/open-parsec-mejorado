# Installation

Open Parsec mejorado se instala con systemd (Ubuntu 24.04-26.x, Arch Linux) o runit (Void Linux). Todos los metodos instalan el host bajo `/opt/open-parsec`, los helpers en `/usr/libexec` y la integracion de escritorio; no modifican drivers, Secure Boot ni el login automatico.

## AppImage (amd64)

1. Descarga `open-parsec-0.2.0-mejorado3-x86_64.AppImage` y su `.sha256` desde la pagina de Releases.
2. Verifica y ejecuta desde una terminal:

```sh
sha256sum -c open-parsec-0.2.0-mejorado3-x86_64.AppImage.sha256
chmod +x open-parsec-0.2.0-mejorado3-x86_64.AppImage
./open-parsec-0.2.0-mejorado3-x86_64.AppImage --install
sudo open-parsec-login --install
python3 /opt/open-parsec/scripts/setup-desktop.py
```

La AppImage incluye los binarios del host, la interfaz GTK, los helpers y el instalador de la integracion del sistema. Al ejecutarla sin argumentos abre la interfaz; si el host todavia no esta instalado, pide permisos de administrador e instala la misma integracion que el archivo `.tar.gz` (systemd o runit, polkit, polkit rule, lanzador y autostart). `--install` hace esa instalacion o actualizacion de forma explicita; `--uninstall` quita los archivos del programa y la integracion del servicio pero conserva `/etc/openparsec` y `~/.config/openparsec`.

Usa la Python 3 con GTK 3/PyGObject y `libayatana-appindicator3` de la distribucion (Ubuntu: `python3-gi gir1.2-gtk-3.0 libayatana-appindicator3-1`; Arch: `python-gobject gtk3 libayatana-appindicator`; Void: `python3-gobject gtk+3 libayatana-appindicator`). La linea de comandos tambien se puede usar desde la AppImage, por ejemplo `./open-parsec-0.2.0-mejorado3-x86_64.AppImage doctor` o `--version`. En systemd, habilita el helper de sesion con `systemctl --user daemon-reload && systemctl --user enable --now open-parsec-session.service`; en runit, `setup-desktop.py` crea el autostart XDG de `open-parsecd session` (y muestra la linea `spawn-at-startup` equivalente para niri).

## Paquete `.deb` (Ubuntu 24.04-26.x, amd64)

Descarga `open-parsec_0.2.0-mejorado3_amd64.deb` y su `.sha256` desde Releases:

```sh
sha256sum -c open-parsec_0.2.0-mejorado3_amd64.deb.sha256
sudo apt install ./open-parsec_0.2.0-mejorado3_amd64.deb
sudo open-parsec-login --install
systemctl --user daemon-reload && systemctl --user enable --now open-parsec-session.service
python3 /opt/open-parsec/scripts/setup-desktop.py
```

El paquete instala dependencias de Ubuntu, los binarios, la interfaz, los helpers, la unidad `open-parsecd.service`, la unidad de usuario `open-parsec-session.service` y la regla polkit para el primer usuario regular. Habilita el servicio; `open-parsec-login --install` lo inicia o reinicia con la sesion nueva.

## Arch Linux (systemd)

El `PKGBUILD` esta en `packaging/arch/` y compila los binarios desde el source tarball publicado en Releases. Necesita `rust` (provee `cargo`) y las dependencias de runtime declaradas en el propio `PKGBUILD`.

```sh
sudo pacman -S --needed base-devel git
git clone https://github.com/Nubyunix/open-parsec-mejorado.git
cd open-parsec-mejorado/packaging/arch
makepkg -si
sudo open-parsec-login --install
systemctl --user daemon-reload && systemctl --user enable --now open-parsec-session.service
python3 /opt/open-parsec/scripts/setup-desktop.py
```

El paquete instala las unidades en `/usr/lib/systemd/system` y `/usr/lib/systemd/user`, crea `/etc/openparsec/settings.env` y `session.env`, instala la regla polkit del usuario que lo instalo y habilita `open-parsecd.service`. Si el servicio no quedo iniciado, ejecuta `sudo /usr/libexec/openparsec-service start`. Para actualizar, vuelve a construir el paquete con el `PKGBUILD` nuevo; tus ajustes en `/etc/openparsec` se conservan.

Tambien podes usar `./install.sh` desde el archivo `.tar.gz` o un checkout: instala las dependencias con `pacman`, compila si hace falta y configura todo.

## Void Linux (runit, glibc o musl)

El template para `xbps-src` esta en `packaging/void/open-parsec/` (`template`, `INSTALL`, `REMOVE`, `INSTALL.msg` y `files/open-parsecd/`). Compila desde el source tarball de Releases con `build_helper="rust"`; funciona tanto en Void glibc como en Void musl (compilando localmente, nunca usando binarios glibc de Ubuntu). El `INSTALL` de runtime crea `/etc/openparsec`, la regla polkit, habilita el servicio en `/var/service/open-parsecd` y reinicia el host al actualizar; `REMOVE` lo deshabilita y limpia la regla polkit sin borrar `/etc/openparsec`.

Con un checkout de `void-packages`:

```sh
cp -r /ruta/a/open-parsec-mejorado/packaging/void/open-parsec void-packages/srcpkgs/open-parsec
cd void-packages
./xbps-src pkg open-parsec
sudo xbps-install --repository=hostdir/binpkgs open-parsec
python3 /opt/open-parsec/scripts/setup-desktop.py
sudo open-parsec-login --install
```

El template usa como `distfiles` el source tarball de la release `v0.2.0-mejorado3`, por lo que el primer build necesita red. La sesion de escritorio se inicia con el autostart XDG que crea `setup-desktop.py`; en niri tambien podes agregar `spawn-at-startup "/opt/open-parsec/bin/open-parsecd" "session"` a tu `config.kdl`. El host es un servicio runit con log en `/var/log/open-parsecd/current`.

Tambien podes usar `./install.sh` desde el `.tar.gz` (en musl reconstruye con `cargo` automaticamente) o desde el checkout.

## Archivo `.tar.gz`

Descarga `open-parsec-0.2.0-mejorado3-linux-x86_64.tar.gz` y su `.sha256` desde Releases, verifica y extrae:

```sh
sha256sum -c open-parsec-0.2.0-mejorado3-linux-x86_64.tar.gz.sha256
tar -xzf open-parsec-0.2.0-mejorado3-linux-x86_64.tar.gz
cd open-parsec-0.2.0-mejorado3
./install.sh
```

El checksum detecta corrupcion; no autentica al publicador por si solo. Usa el numero de version del archivo que descargaste.

El instalador corre con tu usuario de escritorio normal, pide sudo, instala dependencias de runtime, instala la aplicacion y los helpers, y te pide iniciar sesion en Parsec. En Ubuntu y Arch los binarios del archivo no necesitan compilador; en Void musl (o si los binarios no son compatibles) compila con Cargo, que debe estar instalado. El host arranca en el boot; el indicador se inicia en segundo plano al entrar a la sesion. `./install.sh --check` valida los prerrequisitos basicos sin cambiar nada.

## Source checkout

Instala Rust estable desde https://rustup.rs, clona este repositorio y ejecuta `./install.sh`. El instalador compila los binarios que falten e instala las dependencias de runtime segun la distribucion (Ubuntu con `apt`, Arch con `pacman`, Void con `xbps-install`). En Void musl siempre se compila desde fuente.

## Requirements and limits

- El instalador automatico soporta Ubuntu 24.04-26.x, Arch Linux y Void Linux, x86_64, con sesion grafica y systemd o runit. Otras distribuciones requieren instalacion manual.
- Hace falta un driver de GPU compatible, runtime de Vulkan y encoder por hardware. El instalador no reemplaza drivers.
- Los cambios de resolucion en GNOME dependen de un modo soportado por el monitor; los EDID personalizados quedan fuera de la instalacion estandar.
- Se requiere acceso a Internet y una cuenta de Parsec para la senalizacion. La compatibilidad de clientes y la captura dependen del hardware y del escritorio.
- El login automatico del escritorio es opcional y lo debe habilitar el usuario para el acceso remoto desatendido. El instalador nunca quita la proteccion de login.
- `openparsec-clipboard.service` no se incluye en este fork: en runit (o si la unidad no existe) el interruptor de portapapeles queda inactivo y la interfaz lo informa.
- No hay garantias para todas las versiones de distribucion o GPUs; la instalacion en maquina limpia y el streaming real necesitan pruebas de release.

## Troubleshooting

```sh
/usr/libexec/openparsec-service status
/usr/libexec/openparsec-service logs recent
open-parsec doctor
```

En systemd: `systemctl status open-parsecd.service`, `systemctl --user status open-parsec-session.service` y `journalctl -u open-parsecd.service -b`. En runit: `sv status open-parsecd` y `tail -n 200 /var/log/open-parsecd/current`.

Si expira la autenticacion, ejecuta de nuevo `sudo open-parsec-login --install`. El icono de bandeja sigue disponible al cerrar la ventana. Nunca compartas `/etc/openparsec/session.env`.

## Uninstall

Desde el archivo extraido o el checkout:

```sh
sudo sh scripts/uninstall-openparsec.sh
# o, si ya esta instalado:
sudo sh /opt/open-parsec/scripts/uninstall-openparsec.sh
```

En systemd, despues indica a tu usuario:

```sh
systemctl --user disable --now open-parsec-session.service
rm -f ~/.config/autostart/org.openparsec.Desktop.desktop
```

El script desinstala el servicio en systemd o runit y quita los archivos del programa, pero conserva `/etc/openparsec` y `~/.config/openparsec`. Si usaste un paquete de la distribucion, desinstalalo con `sudo apt remove open-parsec`, `sudo pacman -R open-parsec` o `sudo xbps-remove open-parsec`; el paquete tambien limpia su integracion y conserva la configuracion. Borra `/etc/openparsec` y `~/.config/openparsec` por separado solo si queres eliminar ajustes y el token de sesion local. Desinstalar no revoca la sesion de Parsec en forma remota.

Para una instalacion por AppImage, `./open-parsec-0.2.0-mejorado3-x86_64.AppImage --uninstall` quita los archivos del programa y la integracion del servicio conservando la misma configuracion y tokens.
