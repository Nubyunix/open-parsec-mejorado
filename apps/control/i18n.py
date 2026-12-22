"""Interface language: English by default, Spanish or French on request.

Strings are written in English in the code; SPANISH and FRENCH map each one to
its translation. The choice is kept in ~/.config/openparsec/ui.json.
"""
import json
from pathlib import Path

from gi.repository import GLib

LANGUAGES = {'en': 'English', 'es': 'Español', 'fr': 'Français'}
ACCENTS = {
    'violet': ('Violet', '#8b5cf6', '#6366f1'),
    'blue': ('Blue', '#3b82f6', '#0ea5e9'),
    'emerald': ('Emerald', '#10b981', '#14b8a6'),
    'amber': ('Amber', '#f59e0b', '#f97316'),
    'rose': ('Rose', '#f43f5e', '#ec4899'),
    'matugen': ('Wallpaper (Matugen)', '#8b5cf6', '#6366f1'),
}
FILE = Path(GLib.get_user_config_dir()) / 'openparsec' / 'ui.json'


def _load_key(key, default):
    try:
        value = json.loads(FILE.read_text()).get(key, default)
        return value
    except (OSError, ValueError, AttributeError):
        return default


def _save_key(key, value):
    try:
        data = json.loads(FILE.read_text())
        data = data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        data = {}
    data[key] = value
    FILE.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    FILE.write_text(json.dumps(data, indent=2) + '\n')


def load_language():
    value = _load_key('language', 'en')
    return value if value in LANGUAGES else 'en'


def save_language(value):
    _save_key('language', value)


def load_accent():
    value = _load_key('accent', 'violet')
    return value if value in ACCENTS else 'violet'


def save_accent(value):
    _save_key('accent', value)


LANGUAGE = load_language()


def _(text):
    if LANGUAGE == 'fr':
        return FRENCH.get(text, text)
    if LANGUAGE == 'es':
        return SPANISH.get(text, text)
    return text


FRENCH = {
    # window and service
    'Connecting to the service…': 'Connexion au service…',
    'Start': 'Démarrer', 'Stop': 'Arrêter', 'Restart': 'Redémarrer',
    'Unapplied changes. Applying restarts the service and disconnects the current session.':
        'Modifications non appliquées. Appliquer redémarre le service et déconnecte la session en cours.',
    'Cancel': 'Annuler', 'Apply': 'Appliquer',
    'Changes discarded.': 'Modifications annulées.',
    'Applying settings and restarting the service…': 'Application des réglages et redémarrage du service…',
    'Settings applied, service restarted.': 'Réglages appliqués, service redémarré.',
    'Could not apply: {}': 'Échec de l’application : {}',
    'Service started.': 'Service démarré.', 'Service stopped.': 'Service arrêté.', 'Service restarted.': 'Service redémarré.',
    'No terminal available for sudo.': 'Aucun terminal disponible pour sudo.',
    'Opened in a terminal: enter your password there.': 'Action ouverte dans un terminal : saisis ton mot de passe là-bas.',
    'Request sent to the host.': 'Demande envoyée à l’hôte.',
    # pages
    'Dashboard': 'Tableau de bord', 'Screens': 'Écrans', 'Profiles': 'Profils', 'Sessions': 'Sessions',
    'Log': 'Journal', 'Settings': 'Réglages',
    # dashboard
    'Parsec client': 'Client Parsec',
    'Main screen': 'Écran principal', 'Second screen': 'Second écran',
    'Screen mode: {}': 'Mode de l’écran : {}',
    'Not streamed': 'Non diffusé', 'Streaming off': 'Diffusion désactivée',
    'Target: {}  ·  {} Mbit/s max.  ·  {}': 'Cible : {}  ·  {} Mbit/s max.  ·  {}',
    'Live performance': 'Performances en direct',
    'Refreshed every 2 seconds while the window is open.': 'Mis à jour toutes les 2 secondes pendant que la fenêtre est ouverte.',
    'NVENC load': 'Charge NVENC', 'Encoding': 'Encodage', 'Network latency': 'Latence réseau',
    'Encoder latency': 'Latence encodeur', 'Encoded streams': 'Flux encodés',
    'Sent: {}': 'Débit envoyé : {}',
    'Native': 'Natif', 'Native ({} Hz)': 'Natif ({} Hz)',
    # live state
    'Online  ·  {} session(s)': 'En ligne  ·  {} session(s)',
    'Online  ·  waiting for a client': 'En ligne  ·  en attente d’un client',
    'Service stopped or unreachable': 'Service arrêté ou injoignable',
    'Offline': 'Hors ligne', 'Waiting': 'En attente', 'Connecting…': 'Connexion…',
    'Clipboard: {}': 'Presse-papiers : {}',
    'active with the owner': 'actif avec le propriétaire', 'ready': 'prêt', 'inactive': 'inactif',
    '  ·  dual screen': '  ·  double écran',
    # screens
    'Mode of each screen, and the FPS, bitrate and codec of each stream. A stream never goes above its screen’s refresh rate.':
        'Mode de chaque écran, et FPS, débit et codec de chaque flux. Un flux ne dépasse jamais la fréquence de son écran.',
    'Reload screens': 'Relire les écrans',
    'Screens unreadable: {}': 'Écrans illisibles : {}',
    'not detected': 'non détecté',
    'Stream this screen': 'Diffuser cet écran',
    '   (current)': '   (actuel)',
    'Switch mode': 'Changer le mode',
    'Screen mode': 'Mode de l’écran',
    'Applied right away on this PC, with 15 s to confirm. ★ = recommended mode.':
        'Appliqué tout de suite sur ce PC, avec 15 s pour confirmer. ★ = mode conseillé.',
    'Stream FPS': 'FPS du flux',
    'Above {} Hz the stream stays capped at {} FPS.': 'Au-delà de {} Hz, le flux reste plafonné à {} FPS.',
    'Max bitrate (Mbit/s)': 'Débit maximal (Mbit/s)',
    'Codec': 'Codec',
    'H.264  (most compatible)': 'H.264  (le plus compatible)',
    'HEVC / H.265  (better picture at the same bitrate)': 'HEVC / H.265  (meilleure image à débit égal)',
    'Falls back to H.264 if the Parsec client cannot decode HEVC.':
        'Repasse en H.264 si le client Parsec ne sait pas décoder le HEVC.',
    'Falls back to H.264 if the Parsec client does not offer HEVC for this screen. Experimental.':
        'Repasse en H.264 si le client Parsec ne propose pas le HEVC pour cet écran. Expérimental.',
    'Custom resolutions': 'Résolutions personnalisées',
    'Width': 'Largeur', 'Height': 'Hauteur', 'Hz': 'Hz',
    'Add and try': 'Ajouter et essayer',
    'Remove': 'Supprimer',
    'Restore my custom resolutions': 'Réactiver mes résolutions',
    'Added to the screen’s EDID (reduced blanking timings). They disappear when the PC restarts; one click brings them back. A screen may refuse a mode: you have 15 s to confirm.':
        'Ajoutées à l’EDID de l’écran (timings à blanking réduit). Elles disparaissent au redémarrage du PC ; un clic les réactive. Un écran peut refuser un mode : tu as 15 s pour confirmer.',
    'None yet.': 'Aucune pour l’instant.',
    'Not active since the last restart': 'Inactive depuis le dernier redémarrage',
    'Needs the one-time install (Settings page).': 'Nécessite l’installation unique (page Réglages).',
    'Blocked by kernel lockdown: this PC boots with Secure Boot, which forbids changing the screen EDID. Custom resolutions require removing the lockdown boot option and disabling Secure Boot.':
        'Bloqué par le verrouillage du noyau : ce PC démarre avec Secure Boot, qui interdit de modifier l’EDID de l’écran. Les résolutions personnalisées nécessitent de retirer l’option de démarrage lockdown et de désactiver Secure Boot.',
    'Kernel lockdown (Secure Boot) blocks custom resolutions.':
        'Le verrouillage du noyau (Secure Boot) bloque les résolutions personnalisées.',
    'Updating the screen’s modes…': 'Mise à jour des modes de l’écran…',
    'The screen refused: {}': 'L’écran a refusé : {}',
    'Mode {} added.': 'Mode {} ajouté.',
    'Mode {} was added but GNOME does not list it: the screen or the link refused it.':
        'Mode {} ajouté, mais GNOME ne le propose pas : l’écran ou la liaison l’a refusé.',
    'Custom resolutions need GNOME or niri (Mutter DisplayConfig); they are not available with this desktop.':
        'Les résolutions personnalisées nécessitent GNOME ou niri (Mutter DisplayConfig) ; elles ne sont pas disponibles avec ce bureau.',
    'At most 6 custom resolutions per screen.': 'Au plus 6 résolutions personnalisées par écran.',
    'Mode refused: {}': 'Mode refusé : {}',
    'Keep this display mode?': 'Garder ce mode d’affichage ?',
    'Revert': 'Revenir', 'Keep': 'Garder',
    '{} switches to {}.': '{} passe en {}.',
    'Reverting automatically in {} s.': 'Retour automatique dans {} s.',
    'Display mode saved.': 'Mode d’affichage enregistré.',
    'Previous mode restored.': 'Mode précédent rétabli.',
    'Display error: {}': 'Erreur d’affichage : {}',
    # profiles
    'A profile changes FPS, bitrate, codecs and dual screen in one click, then restarts the service. A personal profile can also remember the screen modes.':
        'Un profil change FPS, débit, codecs et double écran en un clic, puis redémarre le service. Un profil personnel peut aussi retenir les modes des écrans.',
    'Save the current settings as a profile': 'Enregistrer les réglages actuels comme profil',
    'Profile name': 'Nom du profil', 'Include the screen modes': 'Inclure les modes des écrans', 'Save': 'Enregistrer',
    '   (built-in)': '   (intégré)', 'Delete': 'Supprimer',
    'Main {} · {} Mbit/s': 'Principal {} · {} Mbit/s', 'Second {} · {} Mbit/s': 'Second {} · {} Mbit/s',
    'Second screen off': 'Second écran coupé', 'Modes: {}': 'Modes : {}',
    'Invalid or reserved profile name.': 'Nom de profil invalide ou réservé.',
    'Profile “{}” saved.': 'Profil « {} » enregistré.', 'Profile “{}” deleted.': 'Profil « {} » supprimé.',
    'Profile “{}” applied.': 'Profil « {} » appliqué.',
    'Profile "{}": screen modes changed.': 'Profil « {} » : modes des écrans changés.',
    'Profile modes refused: {}': 'Modes du profil refusés : {}',
    'Gaming': 'Jeu', 'Desktop': 'Bureau', 'Weak connection': 'Connexion faible', 'Single screen': 'Un seul écran',
    # sessions
    'No client connected.': 'Aucun client connecté.', 'Remote client': 'Client distant',
    'Owner': 'Propriétaire', 'Guest': 'Invité', 'connected': 'connecté', 'connecting…': 'connexion…',
    'Disconnect': 'Déconnecter',
    'Wants to connect to this PC': 'Veut se connecter à ce PC',
    'Connection request': 'Demande de connexion', '{} wants to connect to this PC': '{} veut se connecter à ce PC',
    'Reject': 'Refuser', 'Approve': 'Accepter', 'Always allow': 'Toujours autoriser',
    'Permissions:': 'Permissions :', 'Keyboard': 'Clavier', 'Mouse': 'Souris', 'Gamepad': 'Manette',
    'Parsec client connected': 'Client Parsec connecté', 'Parsec client disconnected': 'Client Parsec déconnecté',
    ' (owner)': ' (propriétaire)',
    # log
    'Filter…': 'Filtrer…', 'Hide repetitive lines': 'Masquer les lignes répétitives', 'Follow': 'Suivre',
    'Refresh': 'Actualiser', 'No lines.': 'Aucune ligne.',
    # settings
    'Host': 'Hôte', 'PC name': 'Nom du PC', 'Allow Parsec guests': 'Autoriser les invités Parsec',
    'Approve guests before they connect': 'Approuver les invités avant leur connexion',
    'Clipboard': 'Presse-papiers',
    'Text only, owner only. Takes effect immediately, no restart.':
        'Texte uniquement, réservé au propriétaire. Changement immédiat, sans redémarrage.',
    'Sync with my client': 'Synchroniser avec mon client',
    'Clipboard updated.': 'Presse-papiers mis à jour.', 'Could not change the clipboard.': 'Impossible de modifier le presse-papiers.',
    'Parsec account': 'Compte Parsec', 'Sign in to make this PC reachable in Parsec.': 'Connecte-toi pour rendre ce PC accessible dans Parsec.',
    'Sign in': 'Se connecter', 'Open the Parsec client': 'Ouvrir le client Parsec',
    'The official Parsec client is not installed.': 'Le client Parsec officiel n’est pas installé.',
    'Password-free actions': 'Actions sans mot de passe',
    'Active: settings, service and custom resolutions work without a password.':
        'Actif : réglages, service et résolutions personnalisées fonctionnent sans mot de passe.',
    'Inactive: each action opens a terminal for your password. A one-time install fixes that.':
        'Inactif : chaque action ouvre un terminal pour ton mot de passe. Une installation unique règle ça.',
    'Install (once)': 'Installer (une seule fois)',
    'Language': 'Langue', 'The window restarts in the chosen language.': 'La fenêtre redémarre dans la langue choisie.',
    # tray
    'Show Open Parsec': 'Afficher Open Parsec', 'Minimize': 'Réduire', 'Quit': 'Quitter',
    'Minimized. Restore it from the tray or by opening Open Parsec again.':
        'Réduit. Restaure-le depuis la zone de notification ou en rouvrant Open Parsec.',
    'Minimized. Open Open Parsec again to restore the window.':
        'Réduit. Rouvre Open Parsec pour restaurer la fenêtre.',
    'Start the service': 'Démarrer le service', 'Stop the service': 'Arrêter le service',
    'HOST CONTROL': 'CONTRÔLE DE L’HÔTE', 'HOST STATUS': 'ÉTAT DE L’HÔTE',
    'The host runs only while this window is open.': 'L’hôte ne fonctionne que tant que cette fenêtre est ouverte.',
    'Starting the host service...': 'Démarrage du service hôte…',
    'Host service started.': 'Service hôte démarré.',
    'No service manager found. The host service cannot be started.': 'Aucun gestionnaire de services trouvé. Impossible de démarrer le service hôte.',
    'Could not start the service: {}': 'Impossible de démarrer le service : {}',
    'Could not restore the saved screen modes: {}': 'Impossible de restaurer les modes d’écran enregistrés : {}',
    'Restoring the last screen modes: {}.': 'Restauration des derniers modes d’écran : {}.',
    'Profile screen modes are not available on this PC.': 'Les modes d’écran du profil ne sont pas disponibles sur ce PC.',
    # redesigned interface
    'Online': 'En ligne', 'Running': 'Actif', 'Stopped': 'Arrêté',
    'Start or stop the host service': 'Démarrer ou arrêter le service hôte',
    'Restart the service': 'Redémarrer le service',
    'Quick profiles': 'Profils rapides',
    'Apply a profile to every stream in one click.': 'Applique un profil à tous les flux en un clic.',
    'Last 80 seconds': '80 dernières secondes',
    'Built-in': 'Intégré', 'Custom': 'Personnalisé',
    'Main: {} · {} Mbit/s · {}': 'Principal : {} · {} Mbit/s · {}',
    'Second: {} · {} Mbit/s · {}': 'Second : {} · {} Mbit/s · {}',
    'No active sessions': 'Aucune session active',
    '{} connected  ·  {} pending': 'En ligne : {}  ·  En attente : {}',
    'Open the Parsec client on another device and connect with this PC’s ID. Pending requests appear here when approval is enabled.':
        'Ouvre le client Parsec sur un autre appareil et connecte-toi avec l’ID de ce PC. Les demandes en attente apparaissent ici quand l’approbation est activée.',
    'Accent color': 'Couleur d’accent',
    'Changes the highlights across the window. Saved immediately.':
        'Change les accents de toute la fenêtre. Enregistré immédiatement.',
    'Violet': 'Violet', 'Blue': 'Bleu', 'Emerald': 'Émeraude', 'Amber': 'Ambre', 'Rose': 'Rose',
    'Accent color: {}': 'Couleur d’accent : {}',
    'Copy': 'Copier', 'Log copied to the clipboard.': 'Journal copié dans le presse-papiers.',
    '{} lines': '{} lignes',
    'Wallpaper (Matugen)': 'Fond d’écran (Matugen)',
    'Follows the Material You palette generated by iNiR or matugen from the wallpaper. Updates live when the wallpaper changes.':
        'Suit la palette Material You générée par iNiR ou matugen à partir du fond d’écran. Se met à jour en direct quand le fond change.',
    'Reload palette': 'Recharger la palette',
    'Wallpaper palette: {}  ·  {}': 'Palette du fond d’écran : {}  ·  {}',
    'No wallpaper palette found (iNiR / matugen).': 'Aucune palette du fond d’écran trouvée (iNiR / matugen).',
    'Wallpaper palette reloaded.': 'Palette du fond d’écran rechargée.',
    'Wallpaper palette updated: {}': 'Palette du fond d’écran mise à jour : {}',
    'No wallpaper palette found. Falling back to {}.': 'Aucune palette du fond d’écran trouvée. Utilisation de {}.',
    'current wallpaper': 'fond actuel',
}

SPANISH = {
    # window and service
    'Connecting to the service…': 'Conectando al servicio…',
    'Start': 'Iniciar', 'Stop': 'Detener', 'Restart': 'Reiniciar',
    'Unapplied changes. Applying restarts the service and disconnects the current session.':
        'Cambios sin aplicar. Al aplicar se reinicia el servicio y se desconecta la sesión actual.',
    'Cancel': 'Cancelar', 'Apply': 'Aplicar',
    'Changes discarded.': 'Cambios descartados.',
    'Applying settings and restarting the service…': 'Aplicando ajustes y reiniciando el servicio…',
    'Settings applied, service restarted.': 'Ajustes aplicados, servicio reiniciado.',
    'Could not apply: {}': 'No se pudo aplicar: {}',
    'Service started.': 'Servicio iniciado.', 'Service stopped.': 'Servicio detenido.', 'Service restarted.': 'Servicio reiniciado.',
    'No terminal available for sudo.': 'No hay terminal disponible para sudo.',
    'Opened in a terminal: enter your password there.': 'Se abrió en una terminal: ingresá tu contraseña ahí.',
    'Request sent to the host.': 'Solicitud enviada al host.',
    # pages
    'Dashboard': 'Panel', 'Screens': 'Pantallas', 'Profiles': 'Perfiles', 'Sessions': 'Sesiones',
    'Log': 'Registro', 'Settings': 'Ajustes',
    # dashboard
    'Parsec client': 'Cliente de Parsec',
    'Main screen': 'Pantalla principal', 'Second screen': 'Pantalla secundaria',
    'Screen mode: {}': 'Modo de pantalla: {}',
    'Not streamed': 'No transmitida', 'Streaming off': 'Transmisión apagada',
    'Target: {}  ·  {} Mbit/s max.  ·  {}': 'Objetivo: {}  ·  {} Mbit/s máx.  ·  {}',
    'Live performance': 'Rendimiento en vivo',
    'Refreshed every 2 seconds while the window is open.': 'Se actualiza cada 2 segundos mientras la ventana está abierta.',
    'NVENC load': 'Carga NVENC', 'Encoding': 'Codificación', 'Network latency': 'Latencia de red',
    'Encoder latency': 'Latencia del codificador', 'Encoded streams': 'Streams codificados',
    'Sent: {}': 'Enviado: {}',
    'Native': 'Nativo', 'Native ({} Hz)': 'Nativo ({} Hz)',
    # live state
    'Online  ·  {} session(s)': 'En línea  ·  {} sesión(es)',
    'Online  ·  waiting for a client': 'En línea  ·  esperando un cliente',
    'Service stopped or unreachable': 'Servicio detenido o inaccesible',
    'Offline': 'Sin conexión', 'Waiting': 'Esperando', 'Connecting…': 'Conectando…',
    'Clipboard: {}': 'Portapapeles: {}',
    'active with the owner': 'activo con el propietario', 'ready': 'listo', 'inactive': 'inactivo',
    '  ·  dual screen': '  ·  pantalla dual',
    # screens
    'Mode of each screen, and the FPS, bitrate and codec of each stream. A stream never goes above its screen’s refresh rate.':
        'Modo de cada pantalla y FPS, bitrate y códec de cada stream. Un stream nunca supera la tasa de refresco de su pantalla.',
    'Reload screens': 'Recargar pantallas',
    'Screens unreadable: {}': 'No se pueden leer las pantallas: {}',
    'not detected': 'no detectada',
    'Stream this screen': 'Transmitir esta pantalla',
    '   (current)': '   (actual)',
    'Switch mode': 'Cambiar modo',
    'Screen mode': 'Modo de pantalla',
    'Applied right away on this PC, with 15 s to confirm. ★ = recommended mode.':
        'Se aplica en el momento en esta PC, con 15 s para confirmar. ★ = modo recomendado.',
    'Stream FPS': 'FPS del stream',
    'Above {} Hz the stream stays capped at {} FPS.': 'Por encima de {} Hz el stream queda limitado a {} FPS.',
    'Max bitrate (Mbit/s)': 'Bitrate máximo (Mbit/s)',
    'Codec': 'Códec',
    'H.264  (most compatible)': 'H.264  (más compatible)',
    'HEVC / H.265  (better picture at the same bitrate)': 'HEVC / H.265  (mejor imagen con el mismo bitrate)',
    'Falls back to H.264 if the Parsec client cannot decode HEVC.':
        'Vuelve a H.264 si el cliente de Parsec no puede decodificar HEVC.',
    'Falls back to H.264 if the Parsec client does not offer HEVC for this screen. Experimental.':
        'Vuelve a H.264 si el cliente de Parsec no ofrece HEVC para esta pantalla. Experimental.',
    'Custom resolutions': 'Resoluciones personalizadas',
    'Width': 'Ancho', 'Height': 'Alto', 'Hz': 'Hz',
    'Add and try': 'Agregar y probar', 'Remove': 'Quitar',
    'Restore my custom resolutions': 'Restaurar mis resoluciones personalizadas',
    'Added to the screen’s EDID (reduced blanking timings). They disappear when the PC restarts; one click brings them back. A screen may refuse a mode: you have 15 s to confirm.':
        'Se agregan al EDID de la pantalla (timings de blanking reducido). Desaparecen cuando se reinicia la PC; un clic las vuelve a aplicar. Una pantalla puede rechazar un modo: tenés 15 s para confirmar.',
    'Blocked by kernel lockdown: this PC boots with Secure Boot, which forbids changing the screen EDID. Custom resolutions require removing the lockdown boot option and disabling Secure Boot.':
        'Bloqueado por el lockdown del kernel: esta PC arranca con Secure Boot, que prohíbe cambiar el EDID de la pantalla. Las resoluciones personalizadas requieren quitar la opción de arranque lockdown y desactivar Secure Boot.',
    'Kernel lockdown (Secure Boot) blocks custom resolutions.':
        'El lockdown del kernel (Secure Boot) bloquea las resoluciones personalizadas.',
    'None yet.': 'Todavía ninguna.',
    'Not active since the last restart': 'Inactiva desde el último reinicio',
    'Needs the one-time install (Settings page).': 'Requiere la instalación única (página Ajustes).',
    'Updating the screen’s modes…': 'Actualizando los modos de la pantalla…',
    'The screen refused: {}': 'La pantalla lo rechazó: {}',
    'Mode {} added.': 'Modo {} agregado.',
    'Mode {} was added but GNOME does not list it: the screen or the link refused it.':
        'Se agregó el modo {}, pero GNOME no lo lista: la pantalla o el enlace lo rechazó.',
    'Custom resolutions need GNOME or niri (Mutter DisplayConfig); they are not available with this desktop.':
        'Las resoluciones personalizadas necesitan GNOME o niri (Mutter DisplayConfig); no están disponibles con este escritorio.',
    'At most 6 custom resolutions per screen.': 'Como máximo 6 resoluciones personalizadas por pantalla.',
    'Mode refused: {}': 'Modo rechazado: {}',
    'Keep this display mode?': '¿Mantener este modo de pantalla?',
    'Revert': 'Revertir', 'Keep': 'Mantener',
    '{} switches to {}.': '{} cambia a {}.',
    'Reverting automatically in {} s.': 'Se revierte automáticamente en {} s.',
    'Display mode saved.': 'Modo de pantalla guardado.',
    'Previous mode restored.': 'Modo anterior restaurado.',
    'Display error: {}': 'Error de pantalla: {}',
    # profiles
    'A profile changes FPS, bitrate, codecs and dual screen in one click, then restarts the service. A personal profile can also remember the screen modes.':
        'Un perfil cambia FPS, bitrate, códecs y pantalla dual en un clic, y reinicia el servicio. Un perfil personal también puede recordar los modos de pantalla.',
    'Save the current settings as a profile': 'Guardar los ajustes actuales como perfil',
    'Profile name': 'Nombre del perfil', 'Include the screen modes': 'Incluir los modos de pantalla', 'Save': 'Guardar',
    '   (built-in)': '   (integrado)', 'Delete': 'Borrar',
    'Main {} · {} Mbit/s': 'Principal {} · {} Mbit/s', 'Second {} · {} Mbit/s': 'Secundario {} · {} Mbit/s',
    'Second screen off': 'Pantalla secundaria apagada', 'Modes: {}': 'Modos: {}',
    'Invalid or reserved profile name.': 'Nombre de perfil inválido o reservado.',
    'Profile “{}” saved.': 'Perfil “{}” guardado.', 'Profile “{}” deleted.': 'Perfil “{}” borrado.',
    'Profile “{}” applied.': 'Perfil “{}” aplicado.',
    'Profile "{}": screen modes changed.': 'Perfil “{}”: modos de pantalla cambiados.',
    'Profile modes refused: {}': 'Modos del perfil rechazados: {}',
    'Gaming': 'Juego', 'Desktop': 'Escritorio', 'Weak connection': 'Conexión débil', 'Single screen': 'Una sola pantalla',
    # sessions
    'No client connected.': 'Ningún cliente conectado.', 'Remote client': 'Cliente remoto',
    'Owner': 'Propietario', 'Guest': 'Invitado', 'connected': 'conectado', 'connecting…': 'conectando…',
    'Disconnect': 'Desconectar',
    'Parsec client connected': 'Cliente de Parsec conectado', 'Parsec client disconnected': 'Cliente de Parsec desconectado',
    ' (owner)': ' (propietario)',
    'Wants to connect to this PC': 'Quiere conectarse a esta PC',
    'Connection request': 'Solicitud de conexión', '{} wants to connect to this PC': '{} quiere conectarse a esta PC',
    'Reject': 'Rechazar', 'Approve': 'Aceptar', 'Always allow': 'Aceptar siempre',
    'Permissions:': 'Permisos:', 'Keyboard': 'Teclado', 'Mouse': 'Mouse', 'Gamepad': 'Mando',
    # log
    'Filter…': 'Filtrar…', 'Hide repetitive lines': 'Ocultar líneas repetitivas', 'Follow': 'Seguir',
    'Refresh': 'Actualizar', 'No lines.': 'Sin líneas.',
    # settings
    'Host': 'Host', 'PC name': 'Nombre de la PC', 'Allow Parsec guests': 'Permitir invitados de Parsec',
    'Approve guests before they connect': 'Aprobar invitados antes de que se conecten',
    'Clipboard': 'Portapapeles',
    'Text only, owner only. Takes effect immediately, no restart.':
        'Solo texto, solo propietario. Tiene efecto inmediato, sin reiniciar.',
    'Sync with my client': 'Sincronizar con mi cliente',
    'Clipboard updated.': 'Portapapeles actualizado.', 'Could not change the clipboard.': 'No se pudo cambiar el portapapeles.',
    'Parsec account': 'Cuenta de Parsec', 'Sign in to make this PC reachable in Parsec.': 'Iniciá sesión para que esta PC sea accesible en Parsec.',
    'Sign in': 'Iniciar sesión', 'Open the Parsec client': 'Abrir el cliente de Parsec',
    'The official Parsec client is not installed.': 'El cliente oficial de Parsec no está instalado.',
    'Password-free actions': 'Acciones sin contraseña',
    'Active: settings, service and custom resolutions work without a password.':
        'Activo: ajustes, servicio y resoluciones personalizadas funcionan sin contraseña.',
    'Inactive: each action opens a terminal for your password. A one-time install fixes that.':
        'Inactivo: cada acción abre una terminal para tu contraseña. Una instalación única lo soluciona.',
    'Install (once)': 'Instalar (una sola vez)',
    'Language': 'Idioma', 'The window restarts in the chosen language.': 'La ventana se reinicia en el idioma elegido.',
    # tray
    'Show Open Parsec': 'Mostrar Open Parsec', 'Minimize': 'Minimizar', 'Quit': 'Salir',
    'Minimized. Restore it from the tray or by opening Open Parsec again.':
        'Minimizado. Restauralo desde la bandeja o abriendo Open Parsec de nuevo.',
    'Minimized. Open Open Parsec again to restore the window.':
        'Minimizado. Abrí Open Parsec de nuevo para restaurar la ventana.',
    'Start the service': 'Iniciar el servicio', 'Stop the service': 'Detener el servicio',
    'HOST CONTROL': 'CONTROL DEL HOST', 'HOST STATUS': 'ESTADO DEL HOST',
    'The host runs only while this window is open.': 'El host solo funciona mientras esta ventana está abierta.',
    'Starting the host service...': 'Iniciando el servicio de host…',
    'Host service started.': 'Servicio de host iniciado.',
    'No service manager found. The host service cannot be started.': 'No se encontró un gestor de servicios. No se puede iniciar el servicio de host.',
    'Could not start the service: {}': 'No se pudo iniciar el servicio: {}',
    'Could not restore the saved screen modes: {}': 'No se pudieron restaurar los modos de pantalla guardados: {}',
    'Restoring the last screen modes: {}.': 'Restaurando los últimos modos de pantalla: {}.',
    'Profile screen modes are not available on this PC.': 'Los modos de pantalla del perfil no están disponibles en esta PC.',
    # redesigned interface
    'Online': 'En línea', 'Running': 'Activo', 'Stopped': 'Detenido',
    'Start or stop the host service': 'Iniciar o detener el servicio de host',
    'Restart the service': 'Reiniciar el servicio',
    'Quick profiles': 'Perfiles rápidos',
    'Apply a profile to every stream in one click.': 'Aplicá un perfil a todos los streams en un clic.',
    'Last 80 seconds': 'Últimos 80 segundos',
    'Built-in': 'Integrado', 'Custom': 'Personalizado',
    'Main: {} · {} Mbit/s · {}': 'Principal: {} · {} Mbit/s · {}',
    'Second: {} · {} Mbit/s · {}': 'Secundario: {} · {} Mbit/s · {}',
    'No active sessions': 'Sin sesiones activas',
    '{} connected  ·  {} pending': 'En línea: {}  ·  En espera: {}',
    'Open the Parsec client on another device and connect with this PC’s ID. Pending requests appear here when approval is enabled.':
        'Abrí el cliente de Parsec en otro dispositivo y conectate con el ID de esta PC. Las solicitudes pendientes aparecen acá cuando la aprobación está activada.',
    'Accent color': 'Color de acento',
    'Changes the highlights across the window. Saved immediately.':
        'Cambia los destacados de toda la ventana. Se guarda al instante.',
    'Violet': 'Violeta', 'Blue': 'Azul', 'Emerald': 'Esmeralda', 'Amber': 'Ámbar', 'Rose': 'Rosa',
    'Accent color: {}': 'Color de acento: {}',
    'Copy': 'Copiar', 'Log copied to the clipboard.': 'Registro copiado al portapapeles.',
    '{} lines': '{} líneas',
    'Wallpaper (Matugen)': 'Fondo de pantalla (Matugen)',
    'Follows the Material You palette generated by iNiR or matugen from the wallpaper. Updates live when the wallpaper changes.':
        'Sigue la paleta Material You que iNiR o matugen generan a partir del fondo de pantalla. Se actualiza en vivo cuando cambia el fondo.',
    'Reload palette': 'Recargar paleta',
    'Wallpaper palette: {}  ·  {}': 'Paleta del fondo: {}  ·  {}',
    'No wallpaper palette found (iNiR / matugen).': 'No se encontró una paleta del fondo (iNiR / matugen).',
    'Wallpaper palette reloaded.': 'Paleta del fondo recargada.',
    'Wallpaper palette updated: {}': 'Paleta del fondo actualizada: {}',
    'No wallpaper palette found. Falling back to {}.': 'No se encontró una paleta del fondo. Se usa {}.',
    'current wallpaper': 'fondo actual',
}
