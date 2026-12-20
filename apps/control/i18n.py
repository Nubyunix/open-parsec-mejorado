"""Interface language: English by default, French on request.

Strings are written in English in the code; FRENCH maps each one to its
translation. The choice is kept in ~/.config/openparsec/ui.json.
"""
import json
from pathlib import Path

from gi.repository import GLib

LANGUAGES = {'en': 'English', 'fr': 'Français'}
FILE = Path(GLib.get_user_config_dir()) / 'openparsec' / 'ui.json'


def load_language():
    try:
        value = json.loads(FILE.read_text()).get('language', 'en')
        return value if value in LANGUAGES else 'en'
    except (OSError, ValueError, AttributeError):
        return 'en'


def save_language(value):
    try:
        data = json.loads(FILE.read_text())
        data = data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        data = {}
    data['language'] = value
    FILE.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    FILE.write_text(json.dumps(data, indent=2) + '\n')


LANGUAGE = load_language()


def _(text):
    return FRENCH.get(text, text) if LANGUAGE == 'fr' else text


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
    'Updating the screen’s modes…': 'Mise à jour des modes de l’écran…',
    'The screen refused: {}': 'L’écran a refusé : {}',
    'Mode {} added.': 'Mode {} ajouté.',
    'Mode {} was added but GNOME does not list it: the screen or the link refused it.':
        'Mode {} ajouté, mais GNOME ne le propose pas : l’écran ou la liaison l’a refusé.',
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
    'Profile “{}”: screen modes changed.': 'Profil « {} » : modes des écrans changés.',
    'Profile modes refused: {}': 'Modes du profil refusés : {}',
    'Gaming': 'Jeu', 'Desktop': 'Bureau', 'Weak connection': 'Connexion faible', 'Single screen': 'Un seul écran',
    # sessions
    'No client connected.': 'Aucun client connecté.', 'Remote client': 'Client distant',
    'Owner': 'Propriétaire', 'Guest': 'Invité', 'connected': 'connecté', 'connecting…': 'connexion…',
    'Disconnect': 'Déconnecter',
    'Parsec client connected': 'Client Parsec connecté', 'Parsec client disconnected': 'Client Parsec déconnecté',
    ' (owner)': ' (propriétaire)',
    # log
    'Filter…': 'Filtrer…', 'Hide repetitive lines': 'Masquer les lignes répétitives', 'Follow': 'Suivre',
    'Refresh': 'Actualiser', 'No lines.': 'Aucune ligne.',
    # settings
    'Host': 'Hôte', 'PC name': 'Nom du PC', 'Allow Parsec guests': 'Autoriser les invités Parsec',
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
    'Show Open Parsec': 'Afficher Open Parsec', 'Quit': 'Quitter',
    'Start the service': 'Démarrer le service', 'Stop the service': 'Arrêter le service',
}
