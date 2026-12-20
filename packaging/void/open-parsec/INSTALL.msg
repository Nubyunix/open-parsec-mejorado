Open Parsec installed.

Finish setup in your desktop session (not as root):
  python3 /opt/open-parsec/scripts/setup-desktop.py
  sudo open-parsec-login --install

The host service is enabled for runit; its log is /var/log/open-parsecd/current.
Manage it with /usr/libexec/openparsec-service status|restart|logs.
