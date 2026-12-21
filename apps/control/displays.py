"""GNOME display modes through Mutter's DisplayConfig, in the user's session."""
from gi.repository import Gio, GLib

FACE = 'org.gnome.Mutter.DisplayConfig'
PATH = '/org/gnome/Mutter/DisplayConfig'
SIGNATURE = '(uua(iiduba(ssa{sv}))a{sv})'
TEMPORARY = 1


def call(method, value=None):
    bus = Gio.bus_get_sync(Gio.BusType.SESSION, None)
    return bus.call_sync(FACE, PATH, FACE, method, value, None,
                         Gio.DBusCallFlags.NONE, 3000, None).unpack()


def current_config(state):
    active = {spec[0]: next(m[0] for m in modes if m[6].get('is-current', False))
              for spec, modes, props in state[1]
              if any(m[6].get('is-current', False) for m in modes)}
    return [[x, y, scale, turn, primary, [[s[0], active[s[0]], {}] for s in specs]]
            for x, y, scale, turn, primary, specs, props in state[2]]


def monitors():
    """Each lit monitor: connector, display name and its modes, current first."""
    state = call('GetCurrentState')
    found = []
    for spec, modes, props in state[1]:
        listed = []
        for ident, width, height, refresh, _scale, _scales, extra in modes:
            listed.append({'id': ident, 'width': width, 'height': height,
                           'refresh': refresh, 'vrr': ident.endswith('+vrr'),
                           'current': bool(extra.get('is-current', False)),
                           'preferred': bool(extra.get('is-preferred', False))})
        current = next((m for m in listed if m['current']), None)
        found.append({'connector': spec[0], 'name': props.get('display-name', spec[0]),
                      'vendor': spec[1], 'product': spec[2], 'modes': listed, 'current': current})
    return found


def snapshot():
    return current_config(call('GetCurrentState'))


def apply(config, method):
    state = call('GetCurrentState')
    props = {'layout-mode': GLib.Variant('u', state[3]['layout-mode'])} if 'layout-mode' in state[3] else {}
    call('ApplyMonitorsConfig', GLib.Variant(SIGNATURE, (state[0], method, config, props)))


def with_modes(modes):
    """The current layout with monitors switched to other modes at once.

    Screens to the right move by the change in width so nothing overlaps.
    """
    state = call('GetCurrentState')
    config = current_config(state)
    for connector, mode_id in modes.items():
        monitor = next((m for m in state[1] if m[0][0] == connector), None)
        if monitor is None:
            raise ValueError('Unknown screen: ' + connector)
        old = next(m for m in monitor[1] if m[6].get('is-current', False))
        new = next((m for m in monitor[1] if m[0] == mode_id), None)
        if new is None:
            raise ValueError('Mode unavailable: ' + mode_id)
        logical = next(c for c in config if any(o[0] == connector for o in c[5]))
        if len(logical[5]) != 1:
            raise ValueError('Mirrored screens: set them in the desktop')
        turned = logical[3] % 2
        delta = round(((new[2] if turned else new[1]) - (old[2] if turned else old[1])) / logical[2])
        for c in config:
            if c is not logical and c[0] > logical[0]:
                c[0] += delta
        logical[5][0][1] = mode_id
    return config


def with_mode(connector, mode_id):
    """The current layout with one monitor switched to another mode."""
    return with_modes({connector: mode_id})
