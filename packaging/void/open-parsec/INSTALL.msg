Open Parsec installed.

Finish setup in your desktop session (not as root):
  sudo open-parsec-login --install

Open "Open Parsec" from the application menu: the host starts when the window
opens and stops when it closes. The runit service is supervised in the down
state, so it does not start at boot. Its log is /var/log/open-parsecd/current.
Manage it with /usr/libexec/openparsec-service status|start|stop|restart|logs.
