"""Display modes for the running desktop session.

Supports four backends, tried in this order depending on the session:

* Mutter's DisplayConfig D-Bus API (GNOME, niri)
* KDE's kscreen-doctor (KDE Plasma, X11 or Wayland)
* wlr-randr (wlroots compositors: labwc, Umbriel, MangoWC, sway, ...)
* X11 RandR through xrandr (i3, MATE, JWM, Openbox, LXQt, IceWM, ...)

All changes are temporary for the running session; nothing is written to the
desktop's own configuration files.
"""
import json
import os
import re
import subprocess
import time

from gi.repository import Gio, GLib

FACE = 'org.gnome.Mutter.DisplayConfig'
PATH = '/org/gnome/Mutter/DisplayConfig'
SIGNATURE = '(uua(iiduba(ssa{sv}))a{sv})'
TEMPORARY = 1


class DisplayError(Exception):
    """Raised when the display backend cannot be reached or refuses a change."""

    def __init__(self, message):
        super().__init__(message)
        self.message = str(message)


def _last_line(text):
    lines = [line.strip() for line in (text or '').splitlines() if line.strip()]
    return lines[-1] if lines else ''


def _run(argv, timeout=5):
    try:
        process = subprocess.run(argv, capture_output=True, text=True, timeout=timeout)
    except (OSError, subprocess.TimeoutExpired) as error:
        raise DisplayError(str(error)) from error
    return process.returncode, process.stdout, process.stderr


# ---------- Mutter / niri ----------

def call(method, value=None):
    try:
        bus = Gio.bus_get_sync(Gio.BusType.SESSION, None)
        return bus.call_sync(FACE, PATH, FACE, method, value, None,
                             Gio.DBusCallFlags.NONE, 3000, None).unpack()
    except GLib.Error as error:
        raise DisplayError(error.message) from error


def current_config(state):
    active = {spec[0]: next(m[0] for m in modes if m[6].get('is-current', False))
              for spec, modes, props in state[1]
              if any(m[6].get('is-current', False) for m in modes)}
    return [[x, y, scale, turn, primary, [[s[0], active[s[0]], {}] for s in specs]]
            for x, y, scale, turn, primary, specs, props in state[2]]


def mutter_monitors(state):
    """Each lit monitor: connector, display name and its modes."""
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


def _mutter_state():
    state = call('GetCurrentState')
    if not isinstance(state, (list, tuple)) or len(state) < 4:
        raise DisplayError('Unexpected Mutter display state')
    return state


class MutterBackend:
    name = 'Mutter'
    custom_modes = True

    def probe(self):
        _mutter_state()

    def monitors(self):
        return mutter_monitors(_mutter_state())

    def snapshot(self):
        return current_config(_mutter_state())

    def apply(self, config, method):
        state = _mutter_state()
        props = {'layout-mode': GLib.Variant('u', state[3]['layout-mode'])} if 'layout-mode' in state[3] else {}
        call('ApplyMonitorsConfig', GLib.Variant(SIGNATURE, (state[0], method, config, props)))


# ---------- shared helpers ----------

def _mode_id(width, height, refresh):
    return '%dx%d@%.3f' % (int(width), int(height), float(refresh))


def _snapshot_from_monitors(found):
    config = []
    by_pos = {}
    for monitor in found:
        current = monitor.get('current')
        if not current:
            continue
        x, y = monitor.get('pos') or (0, 0)
        x, y = int(x), int(y)
        spec = [monitor['connector'], current['id'], {}]
        logical = by_pos.get((x, y))
        if logical is not None:
            logical[5].append(spec)
            if monitor.get('primary'):
                logical[4] = True
            continue
        logical = [x, y, float(monitor.get('scale') or 1.0),
                   int(monitor.get('turn') or 0), bool(monitor.get('primary')), [spec]]
        by_pos[(x, y)] = logical
        config.append(logical)
    return config


def _turn_from_transform(transform):
    if transform in ('90', '270', 'flipped-90', 'flipped-270'):
        return 1
    return 0


# ---------- KDE KScreen (kscreen-doctor) ----------

def kscreen_monitors(data):
    """Parse the JSON printed by `kscreen-doctor --json`."""
    if not isinstance(data, dict) or not isinstance(data.get('outputs'), list):
        raise DisplayError('Invalid KScreen configuration')
    found = []
    for output in data['outputs']:
        if not isinstance(output, dict):
            continue
        if output.get('connected') is False:
            continue
        if output.get('enabled') is False:
            continue
        name = output.get('name')
        if not isinstance(name, str) or not name:
            continue
        current_id = output.get('currentModeId')
        preferred = {str(item) for item in output.get('preferredModes') or []}
        listed = []
        current = None
        for mode in output.get('modes') or []:
            if not isinstance(mode, dict):
                continue
            size = mode.get('size') or {}
            try:
                width = int(size.get('width') or 0)
                height = int(size.get('height') or 0)
                refresh = float(mode.get('refreshRate') or 0)
            except (TypeError, ValueError):
                continue
            if width <= 0 or height <= 0:
                continue
            ident = _mode_id(width, height, refresh)
            actual = str(mode.get('id'))
            is_current = current_id is not None and actual == str(current_id)
            existing = next((item for item in listed if item['id'] == ident), None)
            if existing is not None:
                if is_current:
                    existing['current'] = True
                    current = existing
                if actual in preferred:
                    existing['preferred'] = True
                continue
            entry = {'id': ident, 'width': width, 'height': height, 'refresh': refresh,
                     'vrr': False, 'current': is_current, 'preferred': actual in preferred}
            listed.append(entry)
            if is_current:
                current = entry
        pos = output.get('pos') or {}
        try:
            x, y = int(pos.get('x') or 0), int(pos.get('y') or 0)
            scale = float(output.get('scale') or 1.0)
        except (TypeError, ValueError):
            x, y, scale = 0, 0, 1.0
        found.append({'connector': name, 'name': name, 'modes': listed, 'current': current,
                      'pos': (x, y), 'scale': scale, 'turn': 0,
                      'primary': output.get('priority') == 1})
    return found


def _kscreen_mode_actual(output, mode_id):
    for mode in output.get('modes') or []:
        if not isinstance(mode, dict):
            continue
        size = mode.get('size') or {}
        try:
            ident = _mode_id(size.get('width') or 0, size.get('height') or 0,
                             mode.get('refreshRate') or 0)
        except (TypeError, ValueError):
            continue
        if ident == mode_id:
            return str(mode.get('id'))
    return None


class KScreenBackend:
    name = 'KScreen'
    custom_modes = False

    def _config(self):
        code, out, err = _run(['kscreen-doctor', '--json'], timeout=3)
        if code != 0:
            raise DisplayError(_last_line(err or out) or 'kscreen-doctor failed')
        try:
            data = json.loads(out)
        except ValueError as error:
            raise DisplayError(_last_line(err or out) or 'kscreen-doctor returned invalid JSON') from error
        if not isinstance(data, dict) or not isinstance(data.get('outputs'), list):
            raise DisplayError(_last_line(err or out) or 'kscreen-doctor returned an invalid configuration')
        return data

    def probe(self):
        self._config()

    def monitors(self):
        return kscreen_monitors(self._config())

    def snapshot(self):
        return _snapshot_from_monitors(self.monitors())

    def apply(self, config, method):
        data = self._config()
        outputs = {item.get('name'): item for item in data.get('outputs') or [] if isinstance(item, dict)}
        current = {monitor['connector']: monitor for monitor in kscreen_monitors(data)}
        args = []
        for logical in config:
            x, y = logical[0], logical[1]
            for spec in logical[5]:
                connector, mode_id = spec[0], spec[1]
                output = outputs.get(connector)
                monitor = current.get(connector)
                if output is None or monitor is None:
                    raise ValueError('Unknown screen: ' + connector)
                mode = next((item for item in monitor['modes'] if item['id'] == mode_id), None)
                if mode is None:
                    raise ValueError('Mode unavailable: ' + mode_id)
                if not monitor.get('current') or monitor['current']['id'] != mode_id:
                    actual = _kscreen_mode_actual(output, mode_id)
                    if actual is None:
                        raise ValueError('Mode unavailable: ' + mode_id)
                    args.append('output.%s.mode.%s' % (connector, actual))
                pos = output.get('pos') or {}
                if int(pos.get('x') or 0) != int(x) or int(pos.get('y') or 0) != int(y):
                    args.append('output.%s.position.%d,%d' % (connector, int(x), int(y)))
        if not args:
            return
        code, out, err = _run(['kscreen-doctor', *args], timeout=8)
        failed = 'applying config failed' in (out or '').lower()
        if code != 0 or failed:
            raise DisplayError(_last_line(out if failed else (err or out)) or 'kscreen-doctor failed')


# ---------- wlroots (wlr-randr) ----------

def _wlr_head(name, description, enabled, modes, x, y, scale, transform):
    listed = []
    current = None
    for mode in modes:
        if not isinstance(mode, dict):
            continue
        try:
            width = int(mode.get('width') or 0)
            height = int(mode.get('height') or 0)
            refresh = float(mode.get('refresh') or 0)
        except (TypeError, ValueError):
            continue
        if width <= 0 or height <= 0:
            continue
        ident = _mode_id(width, height, refresh)
        is_current = bool(mode.get('current'))
        existing = next((item for item in listed if item['id'] == ident), None)
        if existing is not None:
            if is_current:
                existing['current'] = True
                current = existing
            if mode.get('preferred'):
                existing['preferred'] = True
            continue
        entry = {'id': ident, 'width': width, 'height': height, 'refresh': refresh,
                 'vrr': False, 'current': is_current,
                 'preferred': bool(mode.get('preferred'))}
        listed.append(entry)
        if entry['current']:
            current = entry
    return {'connector': name, 'name': description or name, 'modes': listed, 'current': current,
            'pos': (x, y), 'scale': scale, 'turn': _turn_from_transform(transform),
            'primary': False}


def parse_wlr_json(data):
    if not isinstance(data, list):
        raise DisplayError('Invalid wlr-randr JSON')
    found = []
    for head in data:
        if not isinstance(head, dict) or not head.get('enabled', True):
            continue
        name = head.get('name')
        if not isinstance(name, str) or not name:
            continue
        position = head.get('position') or {}
        try:
            x, y = int(position.get('x') or 0), int(position.get('y') or 0)
            scale = float(head.get('scale') or 1.0)
        except (TypeError, ValueError):
            x, y, scale = 0, 0, 1.0
        found.append(_wlr_head(name, head.get('description') or head.get('model'),
                               True, head.get('modes') or [], x, y, scale,
                               head.get('transform')))
    return found


def parse_wlr_text(text):
    heads = []
    current = None
    for line in (text or '').splitlines():
        if not line.strip():
            continue
        if not line[0].isspace():
            match = re.match(r'^(\S+)(?:\s+"(.*)")?\s*$', line)
            if not match:
                current = None
                continue
            current = {'connector': match.group(1), 'description': match.group(2) or '',
                       'enabled': True, 'modes': [], 'x': 0, 'y': 0, 'scale': 1.0,
                       'transform': 'normal'}
            heads.append(current)
            continue
        if current is None:
            continue
        stripped = line.strip()
        if stripped.startswith('Enabled:'):
            current['enabled'] = stripped.split(':', 1)[1].strip().lower() == 'yes'
        elif stripped.startswith('Position:'):
            match = re.search(r'(-?\d+)\s*,\s*(-?\d+)', stripped)
            if match:
                current['x'], current['y'] = int(match.group(1)), int(match.group(2))
        elif stripped.startswith('Transform:'):
            current['transform'] = stripped.split(':', 1)[1].strip()
        elif stripped.startswith('Scale:'):
            try:
                current['scale'] = float(stripped.split(':', 1)[1].strip())
            except ValueError:
                pass
        else:
            match = re.match(r'^(\d+)x(\d+)\s+px(?:\s*,\s*([\d.]+)\s*Hz)?(?:\s*\(([^)]*)\))?$', stripped)
            if match:
                flags = {item.strip().lower() for item in (match.group(4) or '').split(',') if item.strip()}
                current['modes'].append({'width': int(match.group(1)), 'height': int(match.group(2)),
                                         'refresh': float(match.group(3) or 0),
                                         'preferred': 'preferred' in flags, 'current': 'current' in flags})
    found = []
    for head in heads:
        if not head['enabled']:
            continue
        found.append(_wlr_head(head['connector'], head['description'], True, head['modes'],
                               head['x'], head['y'], head['scale'], head['transform']))
    return found


class WlrRandrBackend:
    name = 'wlr-randr'
    custom_modes = False

    def _raw(self):
        code, out, err = _run(['wlr-randr', '--json'])
        if code == 0:
            try:
                data = json.loads(out)
            except ValueError:
                data = None
            if isinstance(data, list):
                return parse_wlr_json(data)
        code, out, err = _run(['wlr-randr'])
        if code != 0:
            raise DisplayError(_last_line(err or out) or 'wlr-randr failed')
        return parse_wlr_text(out)

    def probe(self):
        self._raw()

    def monitors(self):
        return self._raw()

    def snapshot(self):
        return _snapshot_from_monitors(self.monitors())

    def apply(self, config, method):
        found = {monitor['connector']: monitor for monitor in self.monitors()}
        positions = {}
        for logical in _snapshot_from_monitors(list(found.values())):
            for spec in logical[5]:
                positions[spec[0]] = (logical[0], logical[1])
        args = []
        for logical in config:
            x, y = logical[0], logical[1]
            for spec in logical[5]:
                connector, mode_id = spec[0], spec[1]
                monitor = found.get(connector)
                if monitor is None:
                    raise ValueError('Unknown screen: ' + connector)
                mode = next((item for item in monitor['modes'] if item['id'] == mode_id), None)
                if mode is None:
                    raise ValueError('Mode unavailable: ' + mode_id)
                flags = []
                if not monitor.get('current') or monitor['current']['id'] != mode_id:
                    flags += ['--mode', '%dx%d@%.3f' % (mode['width'], mode['height'], mode['refresh'])]
                old = positions.get(connector)
                if old is None or int(old[0]) != int(x) or int(old[1]) != int(y):
                    flags += ['--pos', '%d,%d' % (int(x), int(y))]
                if flags:
                    args += ['--output', connector, *flags]
        if not args:
            return
        code, out, err = _run(['wlr-randr', *args], timeout=8)
        if code != 0:
            raise DisplayError(_last_line(err or out) or 'wlr-randr failed')


# ---------- X11 RandR (xrandr) ----------

def parse_xrandr(text):
    found = []
    current = None
    for line in (text or '').splitlines():
        if not line.strip():
            continue
        if not line[0].isspace():
            if line.startswith('Screen '):
                current = None
                continue
            match = re.match(r'^(\S+)\s+(connected|disconnected)\b(.*)$', line)
            if not match:
                current = None
                continue
            if match.group(2) != 'connected':
                current = None
                continue
            rest = match.group(3)
            geometry = re.search(r'(\d+)x(\d+)\+(-?\d+)\+(-?\d+)', rest)
            if not geometry:
                current = None
                continue
            rotation = re.sub(r'\([^)]*\)', ' ', rest)
            turn = 1 if re.search(r'\b(left|right)\b', rotation) else 0
            current = {'connector': match.group(1), 'name': match.group(1), 'modes': [],
                       'current': None, 'pos': (int(geometry.group(3)), int(geometry.group(4))),
                       'size': (int(geometry.group(1)), int(geometry.group(2))),
                       'scale': 1.0, 'turn': turn, 'primary': bool(re.search(r'\bprimary\b', rest))}
            found.append(current)
            continue
        if current is None:
            continue
        match = re.match(r'^\s+(\d+)x(\d+)(?:i)?\s+(.+)$', line)
        if not match:
            continue
        width, height = int(match.group(1)), int(match.group(2))
        for token in match.group(3).split():
            rate = re.match(r'^([\d.]+)([*+]*)$', token)
            if not rate:
                continue
            try:
                refresh = float(rate.group(1))
            except ValueError:
                continue
            ident = _mode_id(width, height, refresh)
            flags = rate.group(2)
            existing = next((item for item in current['modes'] if item['id'] == ident), None)
            if existing is not None:
                if '*' in flags:
                    existing['current'] = True
                    current['current'] = existing
                if '+' in flags:
                    existing['preferred'] = True
                continue
            entry = {'id': ident, 'width': width, 'height': height, 'refresh': refresh,
                     'vrr': False, 'current': '*' in flags, 'preferred': '+' in flags}
            current['modes'].append(entry)
            if entry['current']:
                current['current'] = entry
    for monitor in found:
        if monitor['current'] is None and monitor['modes']:
            width, height = monitor.get('size') or (0, 0)
            monitor['current'] = next((item for item in monitor['modes']
                                       if item['width'] == width and item['height'] == height), None)
        monitor.pop('size', None)
    return found


class XrandrBackend:
    name = 'X11 RandR'
    custom_modes = False

    def _query(self):
        code, out, err = _run(['xrandr', '--query'])
        if code != 0:
            raise DisplayError(_last_line(err or out) or 'xrandr failed')
        return parse_xrandr(out)

    def probe(self):
        self._query()

    def monitors(self):
        return self._query()

    def snapshot(self):
        return _snapshot_from_monitors(self.monitors())

    def apply(self, config, method):
        found = {monitor['connector']: monitor for monitor in self.monitors()}
        args = []
        for logical in config:
            x, y = logical[0], logical[1]
            for spec in logical[5]:
                connector, mode_id = spec[0], spec[1]
                monitor = found.get(connector)
                if monitor is None:
                    raise ValueError('Unknown screen: ' + connector)
                mode = next((item for item in monitor['modes'] if item['id'] == mode_id), None)
                if mode is None:
                    raise ValueError('Mode unavailable: ' + mode_id)
                flags = []
                if not monitor.get('current') or monitor['current']['id'] != mode_id:
                    rate = ('%.3f' % mode['refresh']).rstrip('0').rstrip('.')
                    flags += ['--mode', '%dx%d' % (mode['width'], mode['height']), '--rate', rate]
                old = monitor.get('pos') or (0, 0)
                if int(old[0]) != int(x) or int(old[1]) != int(y):
                    flags += ['--pos', '%dx%d' % (int(x), int(y))]
                if flags:
                    args += ['--output', connector, *flags]
        if not args:
            return
        code, out, err = _run(['xrandr', *args], timeout=8)
        if code != 0:
            raise DisplayError(_last_line(err or out) or 'xrandr failed')


# ---------- backend selection ----------

_CACHE = {'backend': None, 'error': None, 'failed_at': 0.0}


def reset_backend():
    _CACHE.update(backend=None, error=None, failed_at=0.0)


def _kde_session():
    if 'KDE' in (os.environ.get('XDG_CURRENT_DESKTOP') or '').upper():
        return True
    if (os.environ.get('KDE_FULL_SESSION') or '').lower() == 'true':
        return True
    return bool(os.environ.get('KDE_SESSION_VERSION'))


def _backend():
    cached = _CACHE['backend']
    if cached is not None:
        return cached
    if _CACHE['error'] is not None and time.monotonic() - _CACHE['failed_at'] < 5:
        raise _CACHE['error']
    desktop = (os.environ.get('XDG_CURRENT_DESKTOP') or '').upper()
    session = (os.environ.get('XDG_SESSION_TYPE') or '').lower()
    wayland = bool(os.environ.get('WAYLAND_DISPLAY')) or session == 'wayland'
    candidates = []
    if _kde_session():
        candidates.append(KScreenBackend)
    candidates.append(MutterBackend)
    if wayland:
        candidates.append(WlrRandrBackend)
    if (os.environ.get('DISPLAY') and not wayland) or session == 'x11':
        candidates.append(XrandrBackend)
    errors = []
    for cls in candidates:
        backend = cls()
        try:
            backend.probe()
        except (DisplayError, ValueError, KeyError, TypeError) as error:
            errors.append(getattr(error, 'message', str(error)))
            continue
        _CACHE.update(backend=backend, error=None, failed_at=0.0)
        return backend
    detail = errors[-1] if errors else 'no display tool available'
    error = DisplayError('No supported display backend found (' + detail + ')')
    _CACHE.update(error=error, failed_at=time.monotonic())
    raise error


def backend_name():
    try:
        return _backend().name
    except DisplayError:
        return None


def supports_custom_modes():
    try:
        return bool(_backend().custom_modes)
    except DisplayError:
        return False


# ---------- public API ----------

def monitors():
    """Each lit monitor: connector, display name and its modes."""
    return _backend().monitors()


def snapshot():
    return _backend().snapshot()


def apply(config, method):
    return _backend().apply(config, method)


def with_modes(modes):
    """The current layout with monitors switched to other modes at once.

    Screens to the right move by the change in width so nothing overlaps.
    """
    found = {monitor['connector']: monitor for monitor in monitors()}
    config = snapshot()
    for connector, mode_id in modes.items():
        monitor = found.get(connector)
        if monitor is None:
            raise ValueError('Unknown screen: ' + connector)
        old = monitor.get('current')
        if old is None:
            raise ValueError('Screen is off: ' + connector)
        new = next((mode for mode in monitor['modes'] if mode['id'] == mode_id), None)
        if new is None:
            raise ValueError('Mode unavailable: ' + mode_id)
        logical = next((item for item in config
                        if any(spec[0] == connector for spec in item[5])), None)
        if logical is None:
            raise ValueError('Unknown screen: ' + connector)
        if len(logical[5]) != 1:
            raise ValueError('Mirrored screens: set them in the desktop')
        turned = logical[3] % 2
        delta = round(((new['height'] if turned else new['width'])
                       - (old['height'] if turned else old['width'])) / logical[2])
        for item in config:
            if item is not logical and item[0] > logical[0]:
                item[0] += delta
        logical[5][0][1] = mode_id
    return config


def with_mode(connector, mode_id):
    """The current layout with one monitor switched to another mode."""
    return with_modes({connector: mode_id})
