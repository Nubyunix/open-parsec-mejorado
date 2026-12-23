# Open Parsec mejorado: notas de version

## 0.2.0-mejorado8 (fork no oficial)

Fork no oficial basado en Open Parsec 0.2.0 (ver `UPSTREAM.md` y `LICENSE`, MIT). Esta version corrige el recorte del contenido en ventanas angostas (por ejemplo, una columna de niri de ~920 px o el minimo de 820 px):

- **Barra lateral fija a la izquierda**: la barra ya no se expande por culpa del boton Start (que tiene `hexpand`); antes GTK le asignaba la mitad del espacio extra y la centraba, corriendo el menu y el dashboard hacia la derecha. Ahora conserva 252 px y el `Gtk.Stack` ocupa todo el ancho restante.
- **Dashboard adaptable**: las cinco tarjetas de rendimiento pasan a un `Gtk.FlowBox` (5 en fila en ventanas anchas, 3+2 en angostas), el nombre del host se elide y las tarjetas de pantalla ya no fuerzan ancho.
- **Pantallas**: los combos de modo y codec se eliden, los campos de resolucion personalizada se acomodan en dos filas y las tarjetas se ajustan al ancho.
- **Ajustes, perfiles y registro**: Ajustes apila sus dos columnas debajo de ~900 px, los perfiles usan un `Gtk.FlowBox` (2 columnas o 1 segun el ancho) y la barra del registro separa busqueda/acciones de los filtros.
- **Pruebas**: pruebas nuevas para `ellipsize_combo` y el umbral de columnas (`is_narrow_layout`); suite completa en 56 pruebas. Verificado en headless con Broadway a 820, 920 y 1180 px en ingles, espanol y frances sin scroll horizontal en ninguna pagina.
- **Paquetes y docs**: version `0.2.0-mejorado8`.

Artefactos de la release `v0.2.0-mejorado8`:

- `open-parsec_0.2.0_amd64.deb` + `.sha256`
- `open-parsec-0.2.0-x86_64.AppImage` + `.sha256`
- `open-parsec-0.2.0-linux-x86_64.tar.gz` + `.sha256`
- `open-parsec-0.2.0-source.tar.gz` + `.sha256` (usado por el PKGBUILD de Arch y el template de Void)

Ver `docs/INSTALL.md` para instalacion, requisitos y desinstalacion.

---

## 0.2.0-mejorado7 (fork no oficial)

Fork no oficial basado en Open Parsec 0.2.0 (ver `UPSTREAM.md` y `LICENSE`, MIT). Esta version suma minimizar, mueve el menu a la izquierda y amplia compatibilidad de escritorios:

- **Menu lateral a la izquierda** (`apps/control/desktop_app.py`): la barra de navegacion y el dock HOST CONTROL pasan al lado izquierdo. El CSS se ajusta para que el borde, el estado seleccionado y el gradiente queden coherentes con la nueva posicion.
- **Minimizar sin detener el host**: el header usa `set_decoration_layout(':maximize,close')` y agrega un boton explicito de minimizar. Minimizar, ocultar desde la bandeja o usar el atajo del escritorio solo oculta la ventana; **no** detiene `open-parsecd`. Al restaurar (bandeja, lanzador o `activate`) la ventana se desiconifica y vuelve al frente.
- **Fallback para compositores sin minimizar**: en Wayland, compositores como niri, MangoWC y dwl pueden ignorar `iconify()`. La app detecta ese caso y oculta la ventana en la bandeja; si no hay bandeja, muestra un aviso para restaurarla abriendo Open Parsec de nuevo.
- **Bandeja mas robusta**: la inicializacion de AppIndicator ya no crashea si falta `libayatana-appindicator3` o `libappindicator3`; en X11 cae a `Gtk.StatusIcon` y en Wayland la app sigue funcionando sin icono. El menu de bandeja agrega **Minimizar**.
- **Compatibilidad multi-escritorio para pantallas** (`apps/control/displays.py`): se agregan backends para Mutter DisplayConfig (GNOME/niri), KScreen/`kscreen-doctor` (KDE Plasma), `wlr-randr` (wlroots: MangoWC, labwc, Umbriel, sway, etc.) y `xrandr` (i3, MATE, JWM, Openbox, LXQt, IceWM y otros X11). La deteccion elige el backend segun sesion y herramientas disponibles; los cambios siguen siendo temporales.
- **Resoluciones personalizadas segun backend**: las resoluciones por EDID quedan habilitadas solo donde el backend es Mutter (GNOME/niri). En KDE/wlroots/X11 la UI muestra un aviso y deshabilita la accion, en vez de fallar.
- **Detalles de UX/compatibilidad**: `parsecd` se busca con `shutil.which` y rutas comunes; la terminal para `sudo` incluye `qterminal`, `lxterminal`, `wezterm`, `urxvt`, `rxvt` y `st`; la ventana usa un tamano inicial mas flexible para pantallas chicas/tiling.
- **Paquetes y docs**: version `0.2.0-mejorado7`, dependencias recomendadas para `wlr-randr`/`xrandr`/KScreen, README/INSTALL actualizados con la compatibilidad de escritorios y el comportamiento de minimizar. Nuevas pruebas en `tests/openparsec/test_displays.py` y `tests/openparsec/test_desktop_helpers.py`.

Artefactos de la release `v0.2.0-mejorado7`:

- `open-parsec_0.2.0_amd64.deb` + `.sha256`
- `open-parsec-0.2.0-x86_64.AppImage` + `.sha256`
- `open-parsec-0.2.0-linux-x86_64.tar.gz` + `.sha256`
- `open-parsec-0.2.0-source.tar.gz` + `.sha256` (usado por el PKGBUILD de Arch y el template de Void)

Ver `docs/INSTALL.md` para instalacion, requisitos y desinstalacion.

---

## 0.2.0-mejorado6 (fork no oficial)

Fork no oficial basado en Open Parsec 0.2.0 (ver `UPSTREAM.md` y `LICENSE`, MIT). Esta version suma la integracion con el fondo de pantalla y matugen:

- **Acento Fondo de pantalla (Matugen)**: nueva opcion en los swatches de la barra lateral y de Ajustes (`apps/control/theme.py`). Sigue la paleta Material You generada desde el fondo de pantalla por iNiR (`~/.local/state/quickshell/user/generated/app-palette.json` o `colors.json`) o por matugen (salidas declaradas en `~/.config/matugen/config.toml` o `templates.json` y archivos `colors.json`/`palette.json` habituales; tambien acepta la salida JSON anidada de plantillas de matugen y, como ultimo recurso, `~/.config/gtk-3.0/gtk.css`).
- **Tema completo, no solo el acento**: con esa opcion la interfaz toma fondos, tarjetas, barra lateral, header, botones, entradas, menus, textos, estados y acentos de la paleta del wallpaper, respetando el contraste (`on_primary`/`on_accent`) y los modos oscuro y claro. El CSS dinamico (`build_css`) usa tokens para todas las superficies; los cinco acentos fijos conservan el tema oscuro original.
- **Actualizacion en vivo**: la app revisa los archivos de paleta cada 2 segundos; si cambia el wallpaper y iNiR/matugen regeneran los colores, la ventana se recolorea sola sin reiniciar. En Ajustes se muestran el nombre del wallpaper, la fuente (`iNiR`, `matugen` o `GTK`), una tira de vista previa de la paleta y el boton **Recargar paleta**. Si no hay paleta disponible, usa Violeta como respaldo y lo avisa.
- La eleccion se guarda en `~/.config/openparsec/ui.json` (`"accent": "matugen"`); el swatch de Matugen muestra un degradado con los colores primario, secundario y terciario actuales.
- Traducciones completas en espanol y frances para todas las cadenas nuevas, pruebas unitarias nuevas (`tests/openparsec/test_theme.py`) y `theme.py` incluido en el `.deb`, AppImage, PKGBUILD de Arch, template de Void y `.tar.gz`.
- Se mantienen el ciclo de vida ligado a la ventana, los modos guardados y restaurados temporalmente, el empaquetado multi-distro y los nombres de archivo `0.2.0`.

Artefactos de la release `v0.2.0-mejorado6`:

- `open-parsec_0.2.0_amd64.deb` + `.sha256`
- `open-parsec-0.2.0-x86_64.AppImage` + `.sha256`
- `open-parsec-0.2.0-linux-x86_64.tar.gz` + `.sha256`
- `open-parsec-0.2.0-source.tar.gz` + `.sha256` (usado por el PKGBUILD de Arch y el template de Void)

Ver `docs/INSTALL.md` para instalacion, requisitos y desinstalacion.

---

## 0.2.0-mejorado5 (fork no oficial)

Fork no oficial basado en Open Parsec 0.2.0 (ver `UPSTREAM.md` y `LICENSE`, MIT). Esta version renueva la interfaz:

- **Nueva disposicion** (`apps/control/desktop_app.py`): barra lateral de control a la derecha con dock **HOST CONTROL** (estado, nombre del host, boton Iniciar/Detener y Reiniciar), navegacion con iconos y badge de sesiones, y pie con swatches de acento, version y nota del ciclo de vida. El header muestra una pill de estado a la izquierda y un titulo centrado con logo; la barra de estado suma un chip de version y las paginas cambian con transiciones direccionales.
- **Colores de acento**: cinco temas (violeta, azul, esmeralda, ambar y rosa) generados con CSS dinamico (`build_css`), aplicados en vivo sin reiniciar y guardados en `~/.config/openparsec/ui.json` (`load_accent`/`save_accent`). Swatches cliqueables en la barra lateral y en Ajustes.
- **Panel**: boton de encendido circular, fila de perfiles rapidos, tarjetas de pantalla con icono y tooltip, y tarjeta de rendimiento en vivo con sparkline de la carga NVENC de los ultimos 80 segundos.
- **Pantallas**: pill con el modo actual en cada tarjeta; las resoluciones personalizadas ahora son plegables (abiertas si hay modos guardados).
- **Perfiles**: grilla de dos columnas con badges Built-in/Custom, lineas Main/Second/Modes y botones Apply/Delete; se sincroniza con los perfiles rapidos y el menu de la bandeja.
- **Sesiones**: resumen de conectados y pendientes, estado vacio con icono y ayuda, tarjeta de solicitud pendiente con encabezado propio y tarjetas de invitado con pills de rol y estado.
- **Registro**: barra con filtro, ocultar lineas repetitivas, seguir, actualizar y copiar al portapapeles; contador de lineas.
- **Ajustes**: dos columnas (idioma segmentado, color de acento y portapapeles; host, cuenta de Parsec y acciones sin contrasena).
- Traducciones completas en espanol y frances para todas las cadenas nuevas; se mantienen el ciclo de vida ligado a la ventana, los modos guardados y restaurados temporalmente, el empaquetado multi-distro y los nombres de archivo `0.2.0`.

Artefactos de la release `v0.2.0-mejorado5`:

- `open-parsec_0.2.0_amd64.deb` + `.sha256`
- `open-parsec-0.2.0-x86_64.AppImage` + `.sha256`
- `open-parsec-0.2.0-linux-x86_64.tar.gz` + `.sha256`
- `open-parsec-0.2.0-source.tar.gz` + `.sha256` (usado por el PKGBUILD de Arch y el template de Void)

Ver `docs/INSTALL.md` para instalacion, requisitos y desinstalacion.

---

## 0.2.0-mejorado4 (fork no oficial)

Fork no oficial basado en Open Parsec 0.2.0 (ver `UPSTREAM.md` y `LICENSE`, MIT). Esta version agrega:

- **Ciclo de vida ligado a la ventana**: el servicio `open-parsecd` y el helper de sesion se inician al abrir Open Parsec y se detienen al cerrarla (boton X, **Salir**, SIGTERM, SIGINT o SIGHUP). La instalacion no habilita ni inicia el servicio en el arranque, no crea autostart y limpia los autostart y la unidad heredados. En runit el servicio queda enlazado en `/var/service/open-parsecd` con el archivo `down` (supervisado pero detenido) y `openparsec-service start` lo inicia solo para la sesion abierta.
- **Resoluciones recordadas y restauradas al abrir**: el ultimo modo confirmado de cada pantalla se guarda en `~/.config/openparsec/display-modes.json`. Al abrir la app se aplica como modo temporal del compositor (`ApplyMonitorsConfig` con metodo `TEMPORARY`) con confirmacion de 15 s; si se revierte o vence, se recuerda el modo anterior. Nunca se escriben modos persistentes ni se toca la configuracion de arranque del escritorio.
- **Interfaz redisenada** (`apps/control/desktop_app.py`): tema oscuro con acentos violeta, barra lateral de navegacion, tarjetas de estado y rendimiento en vivo, pantallas con selector de modo y resoluciones personalizadas, perfiles, sesiones/invitados, visor de log con filtros y ajustes; traducciones completas en espanol y frances.
- **Empaquetado multi-distro** para Ubuntu 24.04-26.x, Arch Linux y Void Linux (glibc o musl): paquete `.deb`, AppImage x86_64, `.tar.gz` binario, source tarball, `PKGBUILD` e instalador `xbps-src` con scripts runit y `openparsec-service` (systemd o runit).
- **Helper `openparsec-service`**: `status`, `enabled`, `enable`, `disable`, `start`, `stop`, `restart` y `logs [recent|journal] [lines]`; en runit `disable` crea `down` y detiene, `enable` quita `down`, `start`/`restart` enlazan y activan el servicio.
- **Login sin reinicio innecesario**: `open-parsec-login --install` guarda la sesion y solo reinicia el host si ya estaba activo; si esta detenido lo inicia la proxima apertura de Open Parsec.
- **Base de mejorado2/3**: soporte niri/Wayland con conectores HDMI-A-1/HDMI-A-2, aprobacion de invitados con notificaciones y avatares, permisos de entrada, correcciones de NVENC y salida dual, y degradacion del portapapeles cuando no hay systemd de usuario.
- **Sin modo `--background`**: abrir la app muestra la ventana e inicia el host; cerrarla lo detiene. El icono de bandeja existe mientras la aplicacion esta abierta.

Artefactos de la release `v0.2.0-mejorado4`:

- `open-parsec_0.2.0_amd64.deb` + `.sha256`
- `open-parsec-0.2.0-x86_64.AppImage` + `.sha256`
- `open-parsec-0.2.0-linux-x86_64.tar.gz` + `.sha256`
- `open-parsec-0.2.0-source.tar.gz` + `.sha256` (usado por el PKGBUILD de Arch y el template de Void)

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
