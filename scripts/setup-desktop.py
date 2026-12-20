#!/usr/bin/env python3
"""Configure background startup for the current desktop user; no privileged changes."""
import os
from pathlib import Path
import shutil
import subprocess
import sys


def has_systemd():
    return Path('/run/systemd/system').is_dir() and shutil.which('systemctl') is not None


def write_autostart(directory, name, lines):
    entry = directory / name
    entry.write_text('\n'.join(lines) + '\n')
    return entry


def main():
    if os.getuid() == 0:
        raise SystemExit('Run as the desktop user, not root.')
    source = Path('/usr/share/applications/org.openparsec.Desktop.desktop')
    directory = Path(os.environ.get('XDG_CONFIG_HOME', Path.home() / '.config')) / 'autostart'
    directory.mkdir(parents=True, exist_ok=True)
    lines = source.read_text().splitlines()
    lines = [line + ' --background' if line.startswith('Exec=') else line for line in lines]
    lines.append('X-GNOME-Autostart-enabled=true')
    write_autostart(directory, source.name, lines)
    if not has_systemd():
        # On runit there is no user service manager, so the session helper is
        # started from the desktop autostart directory instead.
        write_autostart(directory, 'open-parsec-session.desktop', [
            '[Desktop Entry]',
            'Type=Application',
            'Name=Open Parsec session helper',
            'Exec=/opt/open-parsec/bin/open-parsecd session',
            'Terminal=false',
            'NoDisplay=true',
            'X-GNOME-Autostart-enabled=true',
        ])
    # Remove development launchers so desktops use the installed entries.
    local = Path(os.environ.get('XDG_DATA_HOME', Path.home() / '.local/share')) / 'applications'
    for name in ['org.openparsec.Desktop.desktop', 'open-parsec.desktop']:
        (local / name).unlink(missing_ok=True)
    if shutil.which('update-desktop-database') and local.exists():
        subprocess.run(['update-desktop-database', str(local)], check=False)
    print('Background desktop startup configured.')
    if not has_systemd():
        print('Session helper autostart written to %s.' % (directory / 'open-parsec-session.desktop'))
        print('On niri, also add to config.kdl: spawn-at-startup "/opt/open-parsec/bin/open-parsecd" "session"')


if __name__ == '__main__':
    main()
