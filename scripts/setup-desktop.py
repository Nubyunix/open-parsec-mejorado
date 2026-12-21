#!/usr/bin/env python3
"""Remove legacy background startup entries for the current desktop user.

The host service now starts only when the Open Parsec window is opened and
stops when it is closed. This script keeps old autostart launchers and the
legacy user session unit from bringing anything up in the background.
"""
import os
from pathlib import Path
import shutil
import subprocess


def has_systemd():
    return Path('/run/systemd/system').is_dir() and shutil.which('systemctl') is not None


def main():
    if os.getuid() == 0:
        raise SystemExit('Run as the desktop user, not root.')
    directory = Path(os.environ.get('XDG_CONFIG_HOME', Path.home() / '.config')) / 'autostart'
    removed = []
    for name in ('org.openparsec.Desktop.desktop', 'open-parsec-session.desktop'):
        entry = directory / name
        if entry.exists() or entry.is_symlink():
            entry.unlink(missing_ok=True)
            removed.append(str(entry))
    # Remove development launchers so desktops use the installed entries.
    local = Path(os.environ.get('XDG_DATA_HOME', Path.home() / '.local/share')) / 'applications'
    for name in ('org.openparsec.Desktop.desktop', 'open-parsec.desktop'):
        (local / name).unlink(missing_ok=True)
    if shutil.which('update-desktop-database') and local.exists():
        subprocess.run(['update-desktop-database', str(local)], check=False)
    if has_systemd():
        subprocess.run(['systemctl', '--user', 'disable', '--now', 'open-parsec-session.service'],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
    print('Background startup disabled; the host starts only while Open Parsec is open.')
    for path in removed:
        print('Removed legacy autostart %s' % path)


if __name__ == '__main__':
    main()
