#!/usr/bin/env python3
"""Open Parsec native management UI, using the authenticated local host channel.

The host service follows this window: opening the app starts open-parsecd and
starting the session helper, while closing the window (X, Quit or SIGTERM)
stops both. Screen modes are applied as temporary compositor modes only; the
last confirmed choice per connector is kept in ~/.config/openparsec/display-modes.json
and restored temporarily when the app opens, never written to the desktop's
boot configuration.
"""
import ctypes, json, os, re, shutil, signal, socket, subprocess, sys, threading, time
import urllib.request
from pathlib import Path
import gi
gi.require_version('Gtk', '3.0')
from gi.repository import Gtk, GLib, Gio, GdkPixbuf, Pango
try:
    from gi.repository import GLibUnix
except ImportError:
    GLibUnix = None
import control, displays, i18n
from i18n import _
from host_channel import Channel

LOGO = Path(__file__).with_name('assets') / 'openparsec.png'
VERSION = '0.2.0-mejorado4'

def helper_path(name):
    for directory in ('/usr/libexec', '/usr/local/libexec'):
        path = Path(directory) / name
        if path.exists():
            return str(path)
    return '/usr/libexec/' + name

HELPER = helper_path('openparsec-apply')
SERVICE_HELPER = helper_path('openparsec-service')
SESSION_BINARIES = (Path('/opt/open-parsec/bin/open-parsecd'),
                    Path(__file__).resolve().parents[2] / 'bin' / 'open-parsecd')
RUNIT_LOG = '/var/log/open-parsecd/current'
AVATAR_URL = 'https://parsecusercontent.com/avatars/{}/avatar'
AVATAR_MAX_BYTES = 4 * 1024 * 1024
RESTORE_TIMEOUT = 15
LEGACY_SESSION_UNIT = 'open-parsec-session.service'

UNIT = 'open-parsecd.service'
# Config keys of each screen: FPS, bitrate, codec, display connector, DRM connector, role.
SCREENS = (('fps', 'bitrate', 'codec', 'HDMI-A-1', 'HDMI-A-1', 'Main screen'),
           ('fps2', 'bitrate2', 'codec2', 'HDMI-A-2', 'HDMI-A-2', 'Second screen'))
PROFILE_KEYS = ('fps', 'fps2', 'bitrate', 'bitrate2', 'codec', 'codec2', 'dual')
BUILTIN = {
    'Gaming': {'fps': 0, 'fps2': 0, 'bitrate': 50, 'bitrate2': 15, 'codec': 'h264', 'codec2': 'h264', 'dual': True},
    'Desktop': {'fps': 60, 'fps2': 60, 'bitrate': 20, 'bitrate2': 10, 'codec': 'h264', 'codec2': 'h264', 'dual': True},
    'Weak connection': {'fps': 60, 'fps2': 30, 'bitrate': 8, 'bitrate2': 4, 'codec': 'hevc', 'codec2': 'h264', 'dual': True},
    'Single screen': {'fps': 0, 'fps2': 60, 'bitrate': 30, 'bitrate2': 15, 'codec': 'h264', 'codec2': 'h264', 'dual': False},
}
CSS = b'''
window, window.background {
    background-color: #0e1017;
    background-image: linear-gradient(155deg, #12141e 0%, #0c0e15 100%);
    color: #eceef5;
}
headerbar {
    background-color: #141722;
    background-image: none;
    border: none;
    border-bottom: 1px solid rgba(255, 255, 255, 0.06);
    box-shadow: none;
    min-height: 52px;
    padding: 4px 10px;
}
headerbar .title { font-weight: 700; color: #f7f8fc; }
headerbar .subtitle { color: #8f98b0; font-size: 11px; }
headerbar button {
    background-image: none;
    background-color: rgba(255, 255, 255, 0.06);
    border: 1px solid rgba(255, 255, 255, 0.09);
    color: #dfe3ef;
    border-radius: 9px;
    padding: 6px 14px;
    font-weight: 600;
    box-shadow: none;
}
headerbar button:hover { background-color: rgba(255, 255, 255, 0.12); }
headerbar button.primary {
    background-image: linear-gradient(135deg, #8b5cf6, #6366f1);
    border-color: transparent;
    color: #ffffff;
}
.sidebar {
    background-color: #12141d;
    border-right: 1px solid rgba(255, 255, 255, 0.06);
    padding: 16px 0 14px 0;
}
.brand { padding: 2px 18px 14px 18px; }
.brand-name { font-size: 15px; font-weight: 700; color: #f7f8fc; }
.brand-sub { font-size: 9px; font-weight: 700; color: #8f98b0; }
.nav { background: transparent; }
.nav row {
    background-color: transparent;
    border-left: 3px solid transparent;
    border-radius: 10px;
    margin: 3px 10px;
    color: #a7afc6;
}
.nav row:hover { background-color: rgba(255, 255, 255, 0.05); color: #f3f5fb; }
.nav row:selected {
    background-image: linear-gradient(90deg, rgba(139, 92, 246, 0.30), rgba(99, 102, 241, 0.10));
    border-left: 3px solid #9b8cff;
    color: #ffffff;
}
.nav-label { font-weight: 600; }
.side-foot { margin: 8px 14px 0 14px; padding: 12px 4px 0 4px; border-top: 1px solid rgba(255, 255, 255, 0.06); }
.side-version { font-size: 10px; color: #7f89a3; font-weight: 600; }
.card {
    background-color: #181b26;
    background-image: linear-gradient(180deg, rgba(255, 255, 255, 0.028), rgba(255, 255, 255, 0));
    border: 1px solid rgba(255, 255, 255, 0.07);
    border-radius: 16px;
    padding: 18px 20px;
    box-shadow: 0 6px 18px rgba(0, 0, 0, 0.16);
}
.hero {
    background-image: linear-gradient(135deg, #261c52 0%, #1b1d37 55%, #15202f 100%);
    border: 1px solid rgba(155, 140, 255, 0.30);
    padding: 22px 24px;
}
.hero-title { font-size: 24px; font-weight: 800; color: #ffffff; }
.hero-eyebrow { font-size: 10px; font-weight: 700; color: #b9a8ff; }
.logo-badge {
    background-color: rgba(255, 255, 255, 0.07);
    border: 1px solid rgba(255, 255, 255, 0.12);
    border-radius: 18px;
    padding: 8px;
}
.screen-card {
    background-color: #181b26;
    background-image: linear-gradient(160deg, rgba(139, 92, 246, 0.09), rgba(255, 255, 255, 0) 60%);
    border: 1px solid rgba(255, 255, 255, 0.07);
    border-radius: 16px;
    padding: 16px 18px;
    box-shadow: 0 4px 14px rgba(0, 0, 0, 0.14);
}
.inset {
    background-color: #12151f;
    border: 1px solid rgba(255, 255, 255, 0.06);
    border-radius: 12px;
    padding: 14px;
}
.stat {
    background-color: #12151f;
    border: 1px solid rgba(255, 255, 255, 0.06);
    border-radius: 12px;
    padding: 12px 14px;
}
.toolbar {
    background-color: #181b26;
    border: 1px solid rgba(255, 255, 255, 0.07);
    border-radius: 13px;
    padding: 12px 14px;
}
.pending-card {
    background-image: linear-gradient(135deg, rgba(251, 191, 36, 0.10), rgba(255, 255, 255, 0));
    border-color: rgba(251, 191, 36, 0.32);
}
.eyebrow { font-size: 10px; font-weight: 700; color: #a5b4fc; }
.title { font-size: 23px; font-weight: 700; color: #f7f8fc; }
.heading { font-size: 15px; font-weight: 700; color: #f2f4fa; }
.dim { color: #9aa3bb; font-size: 12px; }
.field-label { color: #cdd4e6; font-weight: 600; }
.value { font-size: 23px; font-weight: 700; color: #c4b5fd; }
.value-small { font-size: 16px; font-weight: 600; color: #e4e7f2; }
.ok { color: #4ade80; }
.warn { color: #fbbf24; }
.off { color: #f87171; }
.statusbar {
    background-color: #12141d;
    border-top: 1px solid rgba(255, 255, 255, 0.06);
    padding: 8px 22px;
    color: #9aa3bb;
    font-size: 11px;
}
button {
    background-image: none;
    background-color: #252a3a;
    border: 1px solid rgba(255, 255, 255, 0.08);
    color: #e6e9f4;
    padding: 8px 16px;
    border-radius: 10px;
    font-weight: 600;
    box-shadow: none;
    text-shadow: none;
    -gtk-icon-shadow: none;
}
button:hover { background-color: #2f3548; border-color: rgba(255, 255, 255, 0.15); }
button:active { background-color: #1f2432; }
button.primary {
    background-image: linear-gradient(135deg, #8b5cf6, #6366f1);
    border-color: transparent;
    color: #ffffff;
}
button.primary:hover { background-image: linear-gradient(135deg, #9b70ff, #7477ff); }
button.danger {
    background-color: rgba(248, 113, 113, 0.10);
    border-color: rgba(248, 113, 113, 0.28);
    color: #fca5a5;
}
button.danger:hover { background-color: rgba(248, 113, 113, 0.18); }
button:disabled { opacity: 0.42; }
entry, spinbutton, combobox button {
    background-color: #10131c;
    background-image: none;
    border: 1px solid rgba(255, 255, 255, 0.10);
    border-radius: 9px;
    color: #eef0f7;
    padding: 6px 10px;
    box-shadow: none;
}
entry:focus, spinbutton:focus, combobox button:focus { border-color: #8b5cf6; }
spinbutton entry { border: none; background-color: transparent; padding: 0; }
spinbutton button { padding: 0 7px; background-color: rgba(255, 255, 255, 0.05); border: none; }
combobox arrow { color: #9aa3bb; min-width: 14px; min-height: 14px; }
checkbutton { color: #dfe3ef; }
switch {
    background-color: #2a3042;
    border: 1px solid rgba(255, 255, 255, 0.10);
    border-radius: 999px;
}
switch:checked { background-image: linear-gradient(135deg, #8b5cf6, #6366f1); border-color: transparent; }
switch slider { background-color: #f8fafc; border-radius: 999px; border: none; }
textview, textview text { background-color: #0c0f16; color: #d7dcec; font-family: monospace; font-size: 11px; }
.journal-frame { background-color: #0c0f16; border: 1px solid rgba(255, 255, 255, 0.07); border-radius: 12px; }
scrollbar slider { background-color: rgba(255, 255, 255, 0.14); border-radius: 999px; min-width: 6px; min-height: 6px; }
scrollbar slider:hover { background-color: rgba(255, 255, 255, 0.26); }
infobar.pending revealer > box {
    background-image: linear-gradient(135deg, rgba(139, 92, 246, 0.24), rgba(251, 191, 36, 0.10));
    background-color: #1d1a33;
    border: 1px solid rgba(155, 140, 255, 0.35);
    border-radius: 12px;
    padding: 8px 12px;
    margin: 14px 26px 0 26px;
    color: #ffffff;
}
infobar.pending button { padding: 6px 14px; }
messagedialog { background-color: #181b26; }
menu, .menu, popover { background-color: #1a1e2b; color: #e8ebf5; border: 1px solid rgba(255, 255, 255, 0.08); border-radius: 10px; }
menuitem:hover { background-color: rgba(139, 92, 246, 0.25); }
tooltip { background-color: #10131c; color: #e8ebf5; border-radius: 8px; border: 1px solid rgba(255, 255, 255, 0.1); }
'''


def run(argv, timeout=8):
    try:
        p = subprocess.run(argv, capture_output=True, text=True, timeout=timeout)
        return p.returncode, (p.stdout + p.stderr).strip()
    except (OSError, subprocess.TimeoutExpired) as error:
        return 1, str(error)


def background(argv, done, timeout=60):
    """Run a command off the UI thread and hand (code, output) back to it."""
    threading.Thread(target=lambda: GLib.idle_add(done, *run(argv, timeout)), daemon=True).start()


def background_call(function, done):
    """Run a result-returning function off the UI thread."""
    threading.Thread(target=lambda: GLib.idle_add(done, *function()), daemon=True).start()


def service_logs(recent=False, lines=1500):
    """Read the host service log from journald or the runit log file."""
    if os.path.isdir('/run/systemd/system') and shutil.which('journalctl'):
        if recent:
            argv = ['journalctl', '-u', UNIT, '--since=-5s', '-o', 'cat', '--no-pager']
        else:
            argv = ['journalctl', '-u', UNIT, '-b', '-n', str(lines), '-o', 'short', '--no-pager']
        code, out = run(argv, 4 if recent else 10)
        if code == 0:
            return code, out
    if os.path.exists(SERVICE_HELPER):
        argv = [SERVICE_HELPER, 'logs', 'recent' if recent else 'journal', str(200 if recent else lines)]
        code, out = run(argv, 10)
        if code == 0:
            return code, out
    try:
        with open(RUNIT_LOG, errors='replace') as stream:
            content = stream.read().splitlines()
        return 0, '\n'.join(content[-(200 if recent else lines):])
    except OSError as error:
        return 1, str(error)


def fps_text(value):
    return _('Native') if value == 0 else f'{value} FPS'


def codec_text(value):
    return 'HEVC' if value == 'hevc' else 'H.264'


def mode_text(mode):
    if not mode:
        return '—'
    return f"{mode['width']} × {mode['height']}  ·  {round(mode['refresh'])} Hz" + ('  ·  VRR' if mode['vrr'] else '')


MODE_ID = re.compile(r'(\d{2,5})x(\d{2,5})@([\d.]+)')


def resolve_mode(monitor, saved, customs=()):
    """Find a mode currently listed on a monitor for a saved id or custom spec."""
    if not monitor or not saved:
        return None
    if any(m['id'] == saved for m in monitor['modes']):
        return saved
    def find(text):
        match = MODE_ID.search(text)
        if not match:
            return None
        width, height, hz = int(match.group(1)), int(match.group(2)), float(match.group(3))
        return next((m['id'] for m in monitor['modes'] if not m['vrr'] and m['width'] == width
                     and m['height'] == height and abs(m['refresh'] - hz) < 0.6), None)
    found = find(saved)
    if found:
        return found
    for spec in customs:
        if saved == spec or saved.startswith(spec + '@'):
            found = find(spec)
            if found:
                return found
    return None


def last_line(output):
    return output.strip().splitlines()[-1] if output.strip() else '?'


def kernel_lockdown():
    """True while kernel lockdown (e.g. Secure Boot) forbids changing the EDID."""
    try:
        state = Path('/sys/kernel/security/lockdown').read_text()
    except OSError:
        return False
    return '[integrity]' in state or '[confidentiality]' in state


class Stats:
    """Live figures read every two seconds from the service journal and the GPU."""
    GUEST = re.compile(r'guest: attempt=\S+ .*?\bcodec=(\w+) mbps=([\d.]+).*?\bencode_ms=([\d.]+).*?\bsrtt=([\d.]+)')
    SECOND = re.compile(r'dual: video 1 .*?\bmbps=([\d.]+)')

    def __init__(self, callback):
        self.callback = callback
        self.active = threading.Event()
        threading.Thread(target=self.loop, daemon=True).start()

    def loop(self):
        while True:
            self.active.wait()
            GLib.idle_add(self.callback, self.sample())
            threading.Event().wait(2)

    def sample(self):
        result = {}
        code, out = service_logs(recent=True)
        for line in out.splitlines() if code == 0 else []:
            if match := self.GUEST.search(line):
                result.update(mbps=float(match[2]), encode_ms=float(match[3]), rtt=float(match[4]))
            elif match := self.SECOND.search(line):
                result['mbps2'] = float(match[1])
        code, out = run(['nvidia-smi', '--query-gpu=utilization.encoder,encoder.stats.sessionCount,'
                         'encoder.stats.averageLatency', '--format=csv,noheader,nounits'], 4)
        if code == 0 and out:
            parts = [p.strip() for p in out.splitlines()[0].split(',')]
            if len(parts) == 3 and all(p.isdigit() for p in parts):
                result.update(nvenc=int(parts[0]), sessions=int(parts[1]), nvenc_ms=int(parts[2]) / 1000)
        return result


class App(Gtk.Application):
    def __init__(self):
        super().__init__(application_id='org.openparsec.Desktop', flags=Gio.ApplicationFlags.DEFAULT_FLAGS)
        self.directory = Path(GLib.get_user_config_dir()) / 'openparsec'
        self.state = {}; self.online = False; self.stats = {}
        self.config = control.load(self.directory); self.applied = dict(self.config)
        self.loading = False; self.seen_state = False; self.connected = set(); self.guest_names = {}; self.guest_signature = None
        self.guest_meta = {}; self.pending_notified = set()
        self.avatar_pixbufs = {}; self.avatar_waiting = {}; self.avatar_failed = {}; self.avatar_lock = threading.Lock()
        self.lifecycle_started = False; self.shutting_down = False
        self.session_process = None; self.session_lock = threading.Lock()
        self.connect('activate', self.activate_ui)
        for signum in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP):
            if GLibUnix is not None:
                GLibUnix.signal_add(GLib.PRIORITY_HIGH, signum, self.on_signal)
            else:
                GLib.unix_signal_add(GLib.PRIORITY_HIGH, signum, self.on_signal)

    # ---------- window ----------
    def activate_ui(self, *_args):
        if hasattr(self, 'window'):
            self.window.show_all(); self.window.present(); self.refresh_dirty(); return
        kick = Gio.SimpleAction.new('kick', GLib.VariantType.new('i'))
        kick.connect('activate', lambda _a, ident: self.request({'kick': ident.get_int32()}))
        self.add_action(kick)
        show = Gio.SimpleAction.new('show', None); show.connect('activate', lambda *_a: self.activate()); self.add_action(show)
        sessions = Gio.SimpleAction.new('show-sessions', None); sessions.connect('activate', lambda *_a: self.show_sessions()); self.add_action(sessions)
        for name, field in (('approve', 'approve'), ('reject', 'reject'), ('always-allow', 'always_allow')):
            action = Gio.SimpleAction.new(name, GLib.VariantType.new('s'))
            action.connect('activate', lambda _a, param, key=field: self.request({key: param.get_string()}))
            self.add_action(action)
        self.window = Gtk.ApplicationWindow(application=self, title='Open Parsec')
        self.window.set_icon_from_file(str(LOGO)); self.window.set_default_size(1120, 780)
        self.window.set_size_request(920, 620)
        self.window.connect('delete-event', self.on_delete)
        self.window.connect('notify::visible', lambda *_a: self.watch_stats())
        css = Gtk.CssProvider(); css.load_from_data(CSS)
        Gtk.StyleContext.add_provider_for_screen(self.window.get_screen(), css, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)

        header = Gtk.HeaderBar(show_close_button=True, title='Open Parsec', subtitle=_('Starting the host service...'))
        self.header = header; self.window.set_titlebar(header)
        self.service_button = Gtk.Button(label=_('Start')); self.service_button.get_style_context().add_class('primary')
        self.service_button.connect('clicked', lambda *_a: self.toggle_service())
        header.pack_end(self.service_button)
        restart = Gtk.Button(label=_('Restart')); restart.connect('clicked', lambda *_a: self.service('restart')); header.pack_end(restart)

        outer = Gtk.Box(orientation=Gtk.Orientation.VERTICAL); outer.get_style_context().add_class('main'); self.window.add(outer)
        self.pending = Gtk.InfoBar(message_type=Gtk.MessageType.INFO, show_close_button=False)
        self.pending.get_style_context().add_class('pending')
        self.pending.get_content_area().add(Gtk.Label(label=_('Unapplied changes. Applying restarts the service and disconnects the current session.'), xalign=0, wrap=True))
        self.pending.add_button(_('Cancel'), Gtk.ResponseType.CANCEL)
        apply_button = self.pending.add_button(_('Apply'), Gtk.ResponseType.OK); apply_button.get_style_context().add_class('primary')
        self.pending.connect('response', lambda _b, r: self.apply() if r == Gtk.ResponseType.OK else self.discard())
        self.pending.set_revealed(False); self.pending.set_no_show_all(True)
        outer.pack_start(self.pending, False, False, 0)

        body = Gtk.Box(); outer.pack_start(body, True, True, 0)
        side = Gtk.Box(orientation=Gtk.Orientation.VERTICAL); side.get_style_context().add_class('sidebar'); side.set_size_request(228, -1)
        body.pack_start(side, False, False, 0)
        brand = Gtk.Box(spacing=10); brand.get_style_context().add_class('brand')
        brand.pack_start(Gtk.Image.new_from_pixbuf(GdkPixbuf.Pixbuf.new_from_file_at_scale(str(LOGO), 30, 30, True)), False, False, 0)
        brand_text = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        brand_name = Gtk.Label(label='Open Parsec', xalign=0); brand_name.get_style_context().add_class('brand-name'); brand_text.pack_start(brand_name, False, False, 0)
        brand_sub = Gtk.Label(label=_('HOST CONTROL'), xalign=0); brand_sub.get_style_context().add_class('brand-sub'); brand_text.pack_start(brand_sub, False, False, 0)
        brand.pack_start(brand_text, True, True, 0); side.pack_start(brand, False, False, 0)
        self.nav = Gtk.ListBox(selection_mode=Gtk.SelectionMode.BROWSE, activate_on_single_click=True)
        self.nav.get_style_context().add_class('nav')
        self.nav.connect('row-selected', self.on_nav_selected)
        side.pack_start(self.nav, False, False, 0)
        foot = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4); foot.get_style_context().add_class('side-foot')
        version_label = Gtk.Label(label='Open Parsec ' + VERSION, xalign=0); version_label.get_style_context().add_class('side-version'); foot.pack_start(version_label, False, False, 0)
        self.text(foot, _('The host runs only while this window is open.'), 'dim')
        side.pack_end(foot, False, False, 0)

        self.stack = Gtk.Stack(); self.stack.set_transition_type(Gtk.StackTransitionType.CROSSFADE); self.stack.set_transition_duration(140)
        self.stack.set_hexpand(True); self.stack.set_vexpand(True)
        body.pack_start(self.stack, True, True, 0)
        self.page_rows = {}
        self.message = Gtk.Label(xalign=0, wrap=True); self.message.get_style_context().add_class('dim')
        statusbar = Gtk.Box(spacing=8); statusbar.get_style_context().add_class('statusbar')
        statusbar.pack_start(Gtk.Image.new_from_icon_name('dialog-information-symbolic', Gtk.IconSize.MENU), False, False, 0)
        statusbar.pack_start(self.message, True, True, 0)
        outer.pack_end(statusbar, False, False, 0)

        self.dashboard_page(); self.screens_page(); self.profiles_page()
        self.sessions_page(); self.journal_page(); self.settings_page()
        self.nav.select_row(self.page_rows['home'])
        self.tray()
        self.stats_reader = Stats(self.render_stats)
        self.channel = Channel(lambda online, state: GLib.idle_add(self.render, online, state))
        self.window.show_all()
        self.refresh_dirty()
        self.start_lifecycle()

    def on_nav_selected(self, _box, row):
        key = getattr(row, 'page_key', None) if row is not None else None
        if key and hasattr(self, 'stack'): self.stack.set_visible_child_name(key)

    def page(self, title, key, icon):
        scroll = Gtk.ScrolledWindow(hscrollbar_policy=Gtk.PolicyType.NEVER)
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=16, margin_start=26, margin_end=26, margin_top=22, margin_bottom=26)
        box.get_style_context().add_class('page')
        scroll.add(box); self.stack.add_named(scroll, key)
        head = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        eyebrow = Gtk.Label(label='OPEN PARSEC  /  LINUX HOST', xalign=0); eyebrow.get_style_context().add_class('eyebrow')
        head.pack_start(eyebrow, False, False, 0)
        heading = Gtk.Label(label=title, xalign=0); heading.get_style_context().add_class('title'); head.pack_start(heading, False, False, 0)
        box.pack_start(head, False, False, 0)
        row = Gtk.ListBoxRow(); row.page_key = key
        content = Gtk.Box(spacing=12, margin_start=16, margin_end=12, margin_top=9, margin_bottom=9)
        icon_widget = Gtk.Image.new_from_icon_name(icon, Gtk.IconSize.MENU); icon_widget.get_style_context().add_class('nav-icon')
        label = Gtk.Label(label=title, xalign=0); label.get_style_context().add_class('nav-label')
        content.pack_start(icon_widget, False, False, 0); content.pack_start(label, True, True, 0)
        row.add(content); self.nav.add(row); self.page_rows[key] = row
        return box

    def card(self, parent, title=None, subtitle=None, style=None):
        card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10); context = card.get_style_context(); context.add_class('card')
        if style: context.add_class(style)
        parent.pack_start(card, False, False, 0)
        if title:
            label = Gtk.Label(label=title, xalign=0); label.get_style_context().add_class('heading'); card.pack_start(label, False, False, 0)
        if subtitle:
            self.text(card, subtitle, 'dim')
        return card

    def text(self, box, text, style=None):
        label = Gtk.Label(label=text, xalign=0, wrap=True); label.set_line_wrap_mode(Pango.WrapMode.WORD_CHAR)
        if style: label.get_style_context().add_class(style)
        box.pack_start(label, False, False, 0); return label

    def button(self, box, text, fn, style=None):
        button = Gtk.Button(label=text); button.connect('clicked', lambda *_a: fn())
        if style: button.get_style_context().add_class(style)
        box.pack_start(button, False, False, 0); return button

    def row(self, grid, line, title, widget, hint=None):
        label = Gtk.Label(label=title, xalign=0); label.set_size_request(190, -1); label.get_style_context().add_class('field-label')
        grid.attach(label, 0, line, 1, 1)
        widget.set_hexpand(True); grid.attach(widget, 1, line, 1, 1)
        if hint:
            note = Gtk.Label(label=hint, xalign=0, wrap=True); note.get_style_context().add_class('dim'); grid.attach(note, 1, line + 1, 1, 1)

    def clear(self, box):
        for child in box.get_children(): box.remove(child)

    def tell(self, text):
        if hasattr(self, 'message'): self.message.set_text(text)

    # ---------- lifecycle ----------
    def on_delete(self, *_args):
        self.shutdown(); return True

    def on_signal(self, *_args):
        self.shutdown(); return GLib.SOURCE_REMOVE

    def quit(self, *_args):
        self.shutdown()

    def start_lifecycle(self):
        if self.lifecycle_started: return
        self.lifecycle_started = True
        self.cleanup_legacy_startup()
        self.start_session_helper()
        self.start_service()
        GLib.timeout_add(500, self.restore_on_open)

    def cleanup_legacy_startup(self):
        config_home = Path(os.environ.get('XDG_CONFIG_HOME', Path.home() / '.config'))
        for name in ('org.openparsec.Desktop.desktop', 'open-parsec-session.desktop'):
            try: (config_home / 'autostart' / name).unlink(missing_ok=True)
            except OSError: pass

    def restore_on_open(self):
        if not self.shutting_down:
            self.restore_screen_modes()
        return False

    def restore_screen_modes(self, connectors=None):
        if self.shutting_down:
            return
        saved = control.load_screen_modes(self.directory)
        if connectors is not None:
            saved = {k: v for k, v in saved.items() if k in connectors}
        if not saved:
            return
        try:
            monitors = {m['connector']: m for m in displays.monitors()}
        except GLib.Error as error:
            self.tell(_('Screens unreadable: {}').format(error.message)); return
        customs = self.custom_modes()
        wanted = {}
        for connector, mode_id in saved.items():
            monitor = monitors.get(connector)
            if not monitor or not monitor.get('current'):
                continue
            resolved = resolve_mode(monitor, mode_id, customs.get(connector, []))
            if resolved and resolved != monitor['current']['id']:
                wanted[connector] = resolved
        if not wanted:
            return
        try:
            before = displays.snapshot()
            displays.apply(displays.with_modes(wanted), displays.TEMPORARY)
        except (GLib.Error, ValueError) as error:
            self.tell(_('Could not restore the saved screen modes: {}').format(getattr(error, 'message', error)))
            return
        labels = []
        for connector, mode_id in wanted.items():
            monitor = monitors.get(connector)
            mode = next((m for m in monitor['modes'] if m['id'] == mode_id), None) if monitor else None
            labels.append(f'{connector}  {mode_text(mode)}')
        self.confirm_layout(before, _('Restoring the last screen modes: {}.').format(', '.join(labels)), wanted)

    def service_argv(self, verb):
        pkexec = shutil.which('pkexec')
        if Path(HELPER).exists():
            if pkexec: return [pkexec, HELPER, verb]
            if os.geteuid() == 0: return [HELPER, verb]
        if Path(SERVICE_HELPER).exists():
            if pkexec: return [pkexec, SERVICE_HELPER, verb]
            if os.geteuid() == 0: return [SERVICE_HELPER, verb]
        systemctl = shutil.which('systemctl')
        if systemctl: return [systemctl, '--no-ask-password', verb, UNIT]
        return None

    def start_service(self):
        if self.shutting_down: return
        argv = self.service_argv('start')
        if not argv:
            self.tell(_('No service manager found. The host service cannot be started.')); return
        self.tell(_('Starting the host service...'))
        def done(code, output):
            if self.shutting_down: return
            if code == 0:
                if self.message.get_text() == _('Starting the host service...'):
                    self.tell(_('Host service started.'))
            else:
                self.tell(_('Could not start the service: {}').format(last_line(output)))
        background(argv, done, 20)

    def stop_service_async(self, on_done=None):
        argv = self.service_argv('stop')
        if not argv:
            if on_done: GLib.idle_add(lambda: (on_done(), False)[1])
            return
        def worker():
            run(argv, 12)
            if on_done: GLib.idle_add(lambda: (on_done(), False)[1])
        threading.Thread(target=worker, daemon=True, name='openparsec-stop-service').start()

    def shutdown(self):
        if self.shutting_down: return
        self.shutting_down = True
        try: self.window.hide()
        except Exception: pass
        self.stop_session_helper()
        finished = {'done': False}
        def finish():
            if finished['done']: return False
            finished['done'] = True
            Gtk.Application.quit(self); return False
        if self.service_argv('stop') is None:
            GLib.idle_add(finish); return
        self.stop_service_async(finish)
        GLib.timeout_add_seconds(15, finish)

    def session_binary(self):
        for path in SESSION_BINARIES:
            if path.is_file() and os.access(str(path), os.X_OK): return str(path)
        return shutil.which('open-parsecd')

    def session_pidfile(self):
        runtime = os.environ.get('XDG_RUNTIME_DIR')
        base = Path(runtime) if runtime and os.path.isdir(runtime) else Path(GLib.get_user_cache_dir()) / 'openparsec'
        return base / f'openparsec-session-{os.getuid()}.pid'

    @staticmethod
    def session_process_matches(pid):
        try: parts = Path(f'/proc/{pid}/cmdline').read_bytes().split(b'\0')
        except OSError: return False
        if not parts or os.path.basename(parts[0].decode('utf-8', 'replace')) != 'open-parsecd': return False
        return len(parts) > 1 and parts[1] == b'session'

    def remember_session_pid(self, pid):
        try: control.atomic(self.session_pidfile(), f'{pid}\n')
        except OSError: pass

    def forget_session_pid(self, pid=None):
        path = self.session_pidfile()
        try:
            if pid is not None and path.read_text().strip() != str(pid): return
            path.unlink()
        except OSError: pass

    def kill_stale_session_helper(self):
        path = self.session_pidfile()
        try: pid = int(path.read_text().strip())
        except (OSError, ValueError): return
        if pid > 1 and pid != os.getpid() and self.session_process_matches(pid):
            try: os.kill(pid, signal.SIGTERM)
            except OSError: pass
        try: path.unlink()
        except OSError: pass

    def start_session_helper(self):
        binary = self.session_binary()
        if not binary: return
        def worker():
            if os.path.isdir('/run/systemd/system') and shutil.which('systemctl'):
                run(['systemctl', '--user', 'disable', '--now', LEGACY_SESSION_UNIT], 4)
            self.kill_stale_session_helper()
            with self.session_lock:
                if self.shutting_down: return
                try:
                    process = subprocess.Popen([binary, 'session'], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                               stderr=subprocess.DEVNULL, start_new_session=True, close_fds=True)
                except OSError:
                    return
                self.session_process = process
                self.remember_session_pid(process.pid)
        threading.Thread(target=worker, daemon=True, name='openparsec-session-helper').start()

    def stop_session_helper(self):
        with self.session_lock:
            process = self.session_process; self.session_process = None
        if process is None: return
        self.forget_session_pid(process.pid)
        try: process.terminate()
        except OSError: pass
        def reap():
            try: process.wait(timeout=2)
            except (subprocess.TimeoutExpired, OSError):
                try: process.kill()
                except OSError: pass
            return False
        threading.Thread(target=reap, daemon=True).start()

    # ---------- settings model ----------
    def change(self, key, value):
        if self.loading: return
        self.config[key] = value; self.refresh_dirty()

    def refresh_dirty(self):
        if not hasattr(self, 'pending'): return
        dirty = self.config != self.applied
        self.pending.set_no_show_all(False); self.pending.set_visible(dirty)
        if dirty: self.pending.show_all()
        self.pending.set_revealed(dirty)

    def discard(self):
        self.config = dict(self.applied); self.fill_screens(); self.fill_settings(); self.refresh_dirty()
        self.tell(_('Changes discarded.'))

    def apply(self, config=None):
        config = config or self.config
        try:
            config = control.save(self.directory, config)
        except (ValueError, OSError) as error:
            self.tell(str(error)); return
        self.config = dict(config)
        if Path(HELPER).exists():
            self.tell(_('Applying settings and restarting the service…'))
            background(['pkexec', HELPER, 'apply'], self.applied_done)
        else:
            source = self.directory / 'settings.env'
            restart = 'openparsec-service' if Path(SERVICE_HELPER).exists() else 'systemctl'
            if restart == 'openparsec-service':
                command = f"sudo install -m 600 '{source}' /etc/openparsec/settings.env && sudo {SERVICE_HELPER} restart"
            else:
                command = f"sudo install -m 600 '{source}' /etc/openparsec/settings.env && sudo systemctl restart {UNIT}"
            self.terminal(['/bin/sh', '-c', command])
            self.applied = dict(self.config); self.refresh_dirty()

    def applied_done(self, code, output):
        if code == 0:
            self.applied = dict(self.config); self.tell(_('Settings applied, service restarted.'))
            self.hostname.set_text(self.config['name'])
        else:
            self.tell(_('Could not apply: {}').format(last_line(output)))
        self.refresh_dirty(); self.update_dashboard_screens(); self.render(self.online, self.state)

    def service(self, verb):
        if Path(HELPER).exists():
            argv = ['pkexec', HELPER, verb]
        elif Path(SERVICE_HELPER).exists():
            argv = ['pkexec', SERVICE_HELPER, verb]
        elif shutil.which('systemctl'):
            argv = ['systemctl', '--no-ask-password', verb, UNIT]
        else:
            self.tell(_('Could not apply: {}').format('no service manager found')); return
        def done(code, output):
            if code != 0:
                fallback = ['sudo', SERVICE_HELPER, verb] if Path(SERVICE_HELPER).exists() else ['sudo', 'systemctl', verb, UNIT]
                self.terminal(fallback); return
            self.tell({'start': _('Service started.'), 'stop': _('Service stopped.'), 'restart': _('Service restarted.')}[verb])
        background(argv, done)

    def toggle_service(self): self.service('stop' if self.online else 'start')

    def terminal(self, argv):
        terminal = None
        for name in ('x-terminal-emulator', 'gnome-terminal', 'kgx', 'konsole',
                     'xfce4-terminal', 'mate-terminal', 'alacritty', 'kitty', 'foot', 'xterm'):
            terminal = shutil.which(name)
            if terminal: break
        if not terminal: self.tell(_('No terminal available for sudo.')); return
        base = os.path.basename(terminal)
        if base in ('gnome-terminal', 'kgx'):
            command = [terminal, '--', *argv]
        elif base in ('xfce4-terminal', 'mate-terminal'):
            command = [terminal, '-x', *argv]
        else:
            command = [terminal, '-e', *argv]
        subprocess.Popen(command)
        self.tell(_('Opened in a terminal: enter your password there.'))

    def request(self, message):
        try: self.channel.request(message); self.tell(_('Request sent to the host.'))
        except (OSError, ValueError) as error: self.tell(str(error))

    # ---------- dashboard ----------
    def dashboard_page(self):
        box = self.page(_('Dashboard'), 'home', 'go-home-symbolic')
        hero = self.card(box, style='hero'); top = Gtk.Box(spacing=16); hero.pack_start(top, False, False, 0)
        logo = Gtk.Box(); logo.get_style_context().add_class('logo-badge')
        logo.pack_start(Gtk.Image.new_from_pixbuf(GdkPixbuf.Pixbuf.new_from_file_at_scale(str(LOGO), 56, 56, True)), False, False, 0)
        top.pack_start(logo, False, False, 0)
        names = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4); top.pack_start(names, True, True, 0)
        self.text(names, _('HOST STATUS'), 'hero-eyebrow')
        name = self.config['name']
        self.hostname = Gtk.Label(label=name if name != 'Open Parsec' else socket.gethostname(), xalign=0)
        self.hostname.get_style_context().add_class('hero-title'); names.pack_start(self.hostname, False, False, 0)
        self.status = self.text(names, _('Connecting to the service…'), 'dim')
        self.clip_status = self.text(names, '', 'dim')
        self.button(top, _('Parsec client'), self.open_parsec).set_valign(Gtk.Align.CENTER)

        screens = Gtk.Box(spacing=16, homogeneous=True); box.pack_start(screens, False, False, 0)
        self.screen_cards = []
        for _screen in SCREENS:
            card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6); card.get_style_context().add_class('screen-card')
            screens.pack_start(card, True, True, 0)
            title = Gtk.Label(xalign=0); title.get_style_context().add_class('heading'); card.pack_start(title, False, False, 0)
            labels = {'title': title, 'mode': self.text(card, '', 'dim'), 'live': Gtk.Label(xalign=0),
                      'target': self.text(card, '', 'dim'), 'sent': self.text(card, '', 'dim')}
            labels['live'].get_style_context().add_class('value'); card.pack_start(labels['live'], False, False, 4)
            card.reorder_child(labels['live'], 2)
            self.screen_cards.append(labels)

        stats = self.card(box, _('Live performance'), _('Refreshed every 2 seconds while the window is open.'))
        grid = Gtk.Box(spacing=12, homogeneous=True); stats.pack_start(grid, False, False, 0)
        self.stat_values = {}
        for key, title in (('nvenc', 'NVENC load'), ('encode_ms', 'Encoding'), ('rtt', 'Network latency'),
                           ('nvenc_ms', 'Encoder latency'), ('sessions', 'Encoded streams')):
            tile = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4); tile.get_style_context().add_class('stat')
            grid.pack_start(tile, True, True, 0)
            value = Gtk.Label(label='—', xalign=0); value.get_style_context().add_class('value')
            caption = Gtk.Label(label=_(title), xalign=0); caption.get_style_context().add_class('dim')
            tile.pack_start(value, False, False, 0); tile.pack_start(caption, False, False, 0); self.stat_values[key] = value
        self.update_dashboard_screens()

    def read_monitors(self):
        try: return {m['connector']: m for m in displays.monitors()}
        except GLib.Error as error:
            self.tell(_('Screens unreadable: {}').format(error.message)); return {}

    def update_dashboard_screens(self):
        found = self.read_monitors()
        for labels, (fps_key, rate_key, codec_key, connector, _drm, role) in zip(self.screen_cards, SCREENS):
            monitor = found.get(connector)
            labels['title'].set_text(f"{_(role)}  ·  {connector}" + (f"  ·  {monitor['name']}" if monitor else ''))
            labels['mode'].set_text(_('Screen mode: {}').format(mode_text(monitor and monitor['current'])))
            off = fps_key == 'fps2' and not self.applied['dual']
            labels['target'].set_text(_('Streaming off') if off else _('Target: {}  ·  {} Mbit/s max.  ·  {}').format(
                fps_text(self.applied[fps_key]), self.applied[rate_key], codec_text(self.applied[codec_key])))

    def render_stats(self, stats):
        self.stats = stats
        for key, label in self.stat_values.items():
            value = stats.get(key)
            label.set_text('—' if value is None else {'nvenc': f'{value} %', 'sessions': str(value)}.get(key, f'{value:.1f} ms'))
        for labels, key in zip(self.screen_cards, ('mbps', 'mbps2')):
            value = stats.get(key)
            labels['sent'].set_text(_('Sent: {}').format('—' if value is None else f'{value:.1f} Mbit/s'))

    def watch_stats(self):
        if hasattr(self, 'stats_reader'):
            (self.stats_reader.active.set if self.window.get_visible() else self.stats_reader.active.clear)()

    # ---------- screens ----------
    def screens_page(self):
        box = self.page(_('Screens'), 'screens', 'video-display-symbolic')
        intro = Gtk.Box(spacing=12); intro.get_style_context().add_class('toolbar'); box.pack_start(intro, False, False, 0)
        label = self.text(intro, _('Mode of each screen, and the FPS, bitrate and codec of each stream. A stream never goes above its screen’s refresh rate.'), 'dim')
        label.set_hexpand(True); label.set_halign(Gtk.Align.START)
        self.button(intro, _('Reload screens'), self.fill_screens).set_valign(Gtk.Align.CENTER)
        self.screens_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=16); box.pack_start(self.screens_box, False, False, 0)
        self.fill_screens()

    def fill_screens(self):
        self.loading = True; self.clear(self.screens_box)
        found = self.read_monitors()
        customs = self.custom_modes()
        for fps_key, rate_key, codec_key, connector, drm, role in SCREENS:
            monitor = found.get(connector)
            card = self.card(self.screens_box, style='screen-card')
            head = Gtk.Box(spacing=12); card.pack_start(head, False, False, 0)
            title = Gtk.Label(label=f"{_(role)}  ·  {connector}  ·  " + (monitor['name'] if monitor else _('not detected')), xalign=0)
            title.get_style_context().add_class('heading'); head.pack_start(title, True, True, 0)
            if fps_key == 'fps2':
                switch = Gtk.Switch(active=self.config['dual'], valign=Gtk.Align.CENTER)
                switch.connect('notify::active', lambda s, _p: self.change('dual', s.get_active()))
                head.pack_end(switch, False, False, 0); head.pack_end(Gtk.Label(label=_('Stream this screen')), False, False, 0)
            grid = Gtk.Grid(column_spacing=16, row_spacing=10); card.pack_start(grid, False, False, 0)
            line = 0
            if monitor:
                modes = Gtk.Box(spacing=8)
                combo = Gtk.ComboBoxText(); combo.set_hexpand(True)
                ordered = sorted(monitor['modes'], key=lambda m: (-m['width'] * m['height'], -m['refresh'], m['vrr']))
                for mode in ordered:
                    combo.append(mode['id'], mode_text(mode) + (_('   (current)') if mode['current'] else '') + ('   ★' if mode['preferred'] else ''))
                if monitor['current']: combo.set_active_id(monitor['current']['id'])
                modes.pack_start(combo, True, True, 0)
                change = Gtk.Button(label=_('Switch mode'))
                change.connect('clicked', lambda _b, c=combo, n=connector: self.change_mode(n, c.get_active_id()))
                modes.pack_start(change, False, False, 0)
                self.row(grid, line, _('Screen mode'), modes, _('Applied right away on this PC, with 15 s to confirm. ★ = recommended mode.')); line += 2
            native = round(monitor['current']['refresh']) if monitor and monitor['current'] else 0
            fps_box = Gtk.Box(spacing=10)
            natif = Gtk.CheckButton(label=_('Native ({} Hz)').format(native) if native else _('Native'))
            spin = Gtk.SpinButton.new_with_range(15, 240, 1)
            spin.set_value(self.config[fps_key] or native or 60); natif.set_active(self.config[fps_key] == 0)
            spin.set_sensitive(self.config[fps_key] != 0)
            def fps_changed(*_a, key=fps_key, n=natif, s=spin):
                s.set_sensitive(not n.get_active()); self.change(key, 0 if n.get_active() else s.get_value_as_int())
            natif.connect('toggled', fps_changed); spin.connect('value-changed', fps_changed)
            fps_box.pack_start(natif, False, False, 0); fps_box.pack_start(spin, True, True, 0)
            self.row(grid, line, _('Stream FPS'), fps_box, _('Above {} Hz the stream stays capped at {} FPS.').format(native, native) if native else None); line += 2
            rate = Gtk.SpinButton.new_with_range(2, 100, 1); rate.set_value(self.config[rate_key])
            rate.connect('value-changed', lambda s, key=rate_key: self.change(key, s.get_value_as_int()))
            self.row(grid, line, _('Max bitrate (Mbit/s)'), rate); line += 1
            codec = Gtk.ComboBoxText()
            codec.append('h264', _('H.264  (most compatible)')); codec.append('hevc', _('HEVC / H.265  (better picture at the same bitrate)'))
            codec.set_active_id(self.config[codec_key]); codec.connect('changed', lambda c, key=codec_key: self.change(key, c.get_active_id()))
            hint = _('Falls back to H.264 if the Parsec client cannot decode HEVC.') if codec_key == 'codec' else \
                _('Falls back to H.264 if the Parsec client does not offer HEVC for this screen. Experimental.')
            self.row(grid, line, _('Codec'), codec, hint); line += 2
            self.custom_section(card, connector, drm, monitor, customs.get(connector, []))
        self.screens_box.show_all(); self.loading = False
        if hasattr(self, 'screen_cards'): self.update_dashboard_screens()

    # ---------- custom resolutions ----------
    def custom_file(self): return self.directory / 'custom-modes.json'

    def custom_modes(self):
        try:
            data = json.loads(self.custom_file().read_text())
            return {k: [m for m in v if isinstance(m, str) and re.fullmatch(r'\d{3,4}x\d{3,4}@\d{2,3}', m)][:6]
                    for k, v in data.items() if isinstance(v, list)} if isinstance(data, dict) else {}
        except (OSError, ValueError):
            return {}

    def save_custom_modes(self, data):
        control.atomic(self.custom_file(), json.dumps(data, indent=2) + '\n')

    @staticmethod
    def listed(monitor, spec):
        width, height, hz = (int(v) for v in re.split('[x@]', spec))
        return monitor and any(m['width'] == width and m['height'] == height and abs(m['refresh'] - hz) < 0.6 for m in monitor['modes'])

    def custom_section(self, card, connector, drm, monitor, saved):
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8); box.get_style_context().add_class('inset')
        card.pack_start(box, False, False, 4)
        title = Gtk.Label(label=_('Custom resolutions'), xalign=0); title.get_style_context().add_class('heading'); box.pack_start(title, False, False, 0)
        self.text(box, _('Added to the screen’s EDID (reduced blanking timings). They disappear when the PC restarts; one click brings them back. A screen may refuse a mode: you have 15 s to confirm.'), 'dim')
        locked = kernel_lockdown()
        if locked:
            self.text(box, _('Blocked by kernel lockdown: this PC boots with Secure Boot, which forbids changing the screen EDID. Custom resolutions require removing the lockdown boot option and disabling Secure Boot.'), 'warn')
        if not saved:
            self.text(box, _('None yet.'), 'dim')
        missing = False
        for spec in saved:
            line = Gtk.Box(spacing=10); box.pack_start(line, False, False, 0)
            line.pack_start(Gtk.Label(label=spec.replace('x', ' × ').replace('@', '  ·  ') + ' Hz', xalign=0), False, False, 0)
            if not self.listed(monitor, spec):
                missing = True
                state = Gtk.Label(label=_('Not active since the last restart')); state.get_style_context().add_class('warn')
                line.pack_start(state, False, False, 0)
            remove = Gtk.Button(label=_('Remove')); remove.get_style_context().add_class('danger')
            remove.set_sensitive(not locked)
            remove.connect('clicked', lambda _b, s=spec: self.remove_custom(connector, drm, s))
            line.pack_end(remove, False, False, 0)
        if missing:
            restore = self.button(box, _('Restore my custom resolutions'), lambda: self.push_custom(connector, drm, saved, None), 'primary')
            restore.set_halign(Gtk.Align.START); restore.set_sensitive(not locked)
        add = Gtk.Box(spacing=8); box.pack_start(add, False, False, 0)
        current = monitor['current'] if monitor and monitor['current'] else {'width': 1920, 'height': 1080, 'refresh': 60}
        spins = []
        for label, low, high, value in ((_('Width'), 640, 4095, current['width']), (_('Height'), 480, 4095, current['height']),
                                        (_('Hz'), 24, 240, round(current['refresh']))):
            add.pack_start(Gtk.Label(label=label), False, False, 0)
            spin = Gtk.SpinButton.new_with_range(low, high, 1); spin.set_value(value); add.pack_start(spin, True, True, 0); spins.append(spin)
        add_button = self.button(add, _('Add and try'), lambda: self.add_custom(connector, drm, *(s.get_value_as_int() for s in spins)), 'primary')
        add_button.set_sensitive(not locked)

    def add_custom(self, connector, drm, width, height, hz):
        spec = f'{width - width % 8}x{height}@{hz}'
        saved = self.custom_modes().get(connector, [])
        if spec not in saved:
            if len(saved) >= 6: self.tell(_('At most 6 custom resolutions per screen.')); return
            saved = saved + [spec]
        self.push_custom(connector, drm, saved, spec)

    def remove_custom(self, connector, drm, spec):
        saved = [s for s in self.custom_modes().get(connector, []) if s != spec]
        self.push_custom(connector, drm, saved, None)

    def push_custom(self, connector, drm, saved, trying):
        if not Path(HELPER).exists():
            self.tell(_('Needs the one-time install (Settings page).')); return
        self.tell(_('Updating the screen’s modes…'))
        def done(code, output):
            if code != 0:
                raw = last_line(output)
                if 'kernel lockdown' in raw:
                    self.tell(_('Kernel lockdown (Secure Boot) blocks custom resolutions.'))
                else:
                    self.tell(_('The screen refused: {}').format(raw))
                return
            data = self.custom_modes(); data[connector] = saved; self.save_custom_modes(data)
            GLib.timeout_add(2000, lambda: self.after_custom(connector, trying) or False)
        background(['pkexec', HELPER, 'modes', drm, *saved], done, 30)

    def after_custom(self, connector, trying):
        self.fill_screens()
        if not trying:
            self.restore_screen_modes({connector})
            return
        monitor = self.read_monitors().get(connector)
        width, height, hz = (int(v) for v in re.split('[x@]', trying))
        match = monitor and next((m for m in monitor['modes'] if m['width'] == width and m['height'] == height
                                  and abs(m['refresh'] - hz) < 0.6 and not m['vrr']), None)
        if not match:
            self.tell(_('Mode {} was added but GNOME does not list it: the screen or the link refused it.').format(trying)); return
        self.tell(_('Mode {} added.').format(trying))
        self.change_mode(connector, match['id'])

    def change_mode(self, connector, mode_id):
        if not mode_id: return
        try:
            before = displays.snapshot()
            displays.apply(displays.with_mode(connector, mode_id), displays.TEMPORARY)
        except (GLib.Error, ValueError, StopIteration) as error:
            self.tell(_('Mode refused: {}').format(getattr(error, 'message', error))); return
        self.confirm_layout(before, _('{} switches to {}.').format(connector, mode_id), {connector: mode_id})

    @staticmethod
    def modes_from_config(config):
        found = {}
        for logical in config or ():
            for spec in logical[5] if len(logical) > 5 and isinstance(logical[5], list) else ():
                if isinstance(spec, (list, tuple)) and len(spec) >= 2 and isinstance(spec[0], str) and isinstance(spec[1], str):
                    found[spec[0]] = spec[1]
        return found

    def remember_modes(self, modes, remove=()):
        if not modes and not remove: return
        saved = control.load_screen_modes(self.directory)
        saved.update(modes)
        for connector in remove: saved.pop(connector, None)
        try:
            control.save_screen_modes(self.directory, saved)
        except (OSError, ValueError) as error:
            self.tell(str(error))

    def confirm_layout(self, before, what, modes):
        dialog = Gtk.MessageDialog(transient_for=self.window, modal=True, message_type=Gtk.MessageType.QUESTION,
                                   buttons=Gtk.ButtonsType.NONE, text=_('Keep this display mode?'))
        dialog.add_buttons(_('Revert'), Gtk.ResponseType.CANCEL, _('Keep'), Gtk.ResponseType.OK)
        dialog.set_default_response(Gtk.ResponseType.OK)
        remaining = [15]
        def tick():
            remaining[0] -= 1
            dialog.format_secondary_text(what + '\n' + _('Reverting automatically in {} s.').format(remaining[0]))
            if remaining[0] <= 0: dialog.response(Gtk.ResponseType.CANCEL); return False
            return True
        dialog.format_secondary_text(what + '\n' + _('Reverting automatically in {} s.').format(15))
        timer = GLib.timeout_add_seconds(1, tick)
        answer = dialog.run(); dialog.destroy()
        if remaining[0] > 0: GLib.source_remove(timer)
        try:
            if answer == Gtk.ResponseType.OK:
                self.remember_modes(modes)
                self.tell(_('Display mode saved.'))
            else:
                displays.apply(before, displays.TEMPORARY)
                # Remember what the reverted screens are back to, so the rejected
                # mode is not proposed again the next time the app opens.
                restored = self.modes_from_config(before)
                self.remember_modes({k: restored[k] for k in modes if k in restored},
                                    [k for k in modes if k not in restored])
                self.tell(_('Previous mode restored.'))
        except (GLib.Error, ValueError) as error:
            self.tell(_('Display error: {}').format(getattr(error, 'message', error)))
        GLib.timeout_add(800, lambda: self.fill_screens() or False)

    # ---------- profiles ----------
    def profiles_file(self): return self.directory / 'profiles.json'

    def custom_profiles(self):
        try:
            data = json.loads(self.profiles_file().read_text())
            return {k: v for k, v in data.items() if isinstance(v, dict)} if isinstance(data, dict) else {}
        except (OSError, ValueError):
            return {}

    def profiles(self): return BUILTIN | self.custom_profiles()

    def profile_label(self, name): return _(name) if name in BUILTIN else name

    def profiles_page(self):
        box = self.page(_('Profiles'), 'profiles', 'emblem-system-symbolic')
        self.text(box, _('A profile changes FPS, bitrate, codecs and dual screen in one click, then restarts the service. A personal profile can also remember the screen modes.'), 'dim')
        self.profiles_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12); box.pack_start(self.profiles_box, False, False, 0)
        save = self.card(box, _('Save the current settings as a profile'))
        line = Gtk.Box(spacing=10); save.pack_start(line, False, False, 0)
        self.profile_name = Gtk.Entry(placeholder_text=_('Profile name')); line.pack_start(self.profile_name, True, True, 0)
        self.profile_modes = Gtk.CheckButton(label=_('Include the screen modes')); line.pack_start(self.profile_modes, False, False, 0)
        self.button(line, _('Save'), self.save_profile, 'primary')
        self.fill_profiles()

    def describe(self, profile):
        parts = [_('Main {} · {} Mbit/s').format(fps_text(profile.get('fps', 0)), profile.get('bitrate', 15)) + ' · ' + codec_text(profile.get('codec', 'h264'))]
        parts.append(_('Second {} · {} Mbit/s').format(fps_text(profile.get('fps2', 60)), profile.get('bitrate2', 15)) + ' · ' + codec_text(profile.get('codec2', 'h264'))
                     if profile.get('dual', True) else _('Second screen off'))
        if profile.get('modes'): parts.append(_('Modes: {}').format(', '.join(f'{k} {v}' for k, v in profile['modes'].items())))
        return '   ·   '.join(parts)

    def fill_profiles(self):
        self.clear(self.profiles_box)
        custom = self.custom_profiles()
        for name, profile in self.profiles().items():
            card = Gtk.Box(spacing=12); card.get_style_context().add_class('card'); self.profiles_box.pack_start(card, False, False, 0)
            texts = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4); card.pack_start(texts, True, True, 0)
            title = Gtk.Label(label=self.profile_label(name) + ('' if name in custom else _('   (built-in)')), xalign=0); title.get_style_context().add_class('heading')
            texts.pack_start(title, False, False, 0); self.text(texts, self.describe(profile), 'dim')
            if name in custom: self.button(card, _('Delete'), lambda n=name: self.delete_profile(n), 'danger').set_valign(Gtk.Align.CENTER)
            self.button(card, _('Apply'), lambda n=name: self.apply_profile(n), 'primary').set_valign(Gtk.Align.CENTER)
        self.profiles_box.show_all()
        if hasattr(self, 'profile_menu'): self.fill_profile_menu()

    def save_profile(self):
        name = self.profile_name.get_text().strip()
        if not re.fullmatch(r'[\w .-]{1,40}', name) or name in BUILTIN or name in {_(b) for b in BUILTIN}:
            self.tell(_('Invalid or reserved profile name.')); return
        profile = {k: self.config[k] for k in PROFILE_KEYS}
        if self.profile_modes.get_active():
            try: profile['modes'] = {m['connector']: m['current']['id'] for m in displays.monitors() if m['current']}
            except GLib.Error: pass
        data = self.custom_profiles(); data[name] = profile
        control.atomic(self.profiles_file(), json.dumps(data, indent=2, ensure_ascii=False) + '\n')
        self.profile_name.set_text(''); self.fill_profiles(); self.tell(_('Profile “{}” saved.').format(name))

    def delete_profile(self, name):
        data = self.custom_profiles(); data.pop(name, None)
        control.atomic(self.profiles_file(), json.dumps(data, indent=2, ensure_ascii=False) + '\n')
        self.fill_profiles(); self.tell(_('Profile “{}” deleted.').format(name))

    def apply_profile(self, name):
        profile = self.profiles().get(name)
        if not profile: return
        config = dict(self.config); config.update({k: profile[k] for k in PROFILE_KEYS if k in profile})
        modes = profile.get('modes') or {}
        if modes:
            try:
                monitors = {m['connector']: m for m in displays.monitors()}
                customs = self.custom_modes()
                resolved = {}; unavailable = False
                for connector, mode_id in modes.items():
                    monitor = monitors.get(connector)
                    if not monitor or not monitor.get('current'):
                        unavailable = True; continue
                    found = resolve_mode(monitor, mode_id, customs.get(connector, []))
                    if not found:
                        unavailable = True; continue
                    if found != monitor['current']['id']: resolved[connector] = found
                if resolved:
                    before = displays.snapshot()
                    displays.apply(displays.with_modes(resolved), displays.TEMPORARY)
                    self.confirm_layout(before, _('Profile "{}": screen modes changed.').format(self.profile_label(name)), resolved)
                elif unavailable:
                    self.tell(_('Profile screen modes are not available on this PC.'))
            except (GLib.Error, ValueError) as error:
                self.tell(_('Profile modes refused: {}').format(getattr(error, 'message', error)))
        self.config = config; self.fill_screens(); self.apply()
        self.tell(_('Profile “{}” applied.').format(self.profile_label(name)))

    # ---------- avatars ----------
    def avatar_file(self, user_id):
        try:
            uid = int(user_id)
        except (TypeError, ValueError):
            return None
        if uid <= 0:
            return None
        return Path(GLib.get_user_cache_dir()) / 'openparsec' / 'avatars' / f'{uid}.img'

    def avatar_pixbuf(self, user_id, size):
        try:
            uid = int(user_id)
        except (TypeError, ValueError):
            return None
        if uid <= 0:
            return None
        key = (uid, size)
        pixbuf = self.avatar_pixbufs.get(key)
        if pixbuf is not None:
            return pixbuf
        path = self.avatar_file(uid)
        if path is None or not path.is_file():
            return None
        try:
            pixbuf = GdkPixbuf.Pixbuf.new_from_file_at_scale(str(path), size, size, True)
        except GLib.Error:
            return None
        self.avatar_pixbufs[key] = pixbuf
        return pixbuf

    def ensure_avatar(self, user_id, size, apply):
        """Hand `apply` a scaled Parsec avatar, downloading it off the UI thread."""
        try:
            uid = int(user_id)
        except (TypeError, ValueError):
            return
        if uid <= 0:
            return
        pixbuf = self.avatar_pixbuf(uid, size)
        if pixbuf is not None:
            apply(pixbuf); return
        if time.monotonic() - self.avatar_failed.get(uid, 0) < 60:
            return
        with self.avatar_lock:
            waiting = self.avatar_waiting.get(uid)
            if waiting is not None:
                waiting.append((size, apply)); return
            self.avatar_waiting[uid] = [(size, apply)]
        def fetch():
            ok = False
            path = self.avatar_file(uid)
            try:
                request = urllib.request.Request(AVATAR_URL.format(uid), headers={'User-Agent': 'OpenParsec/0.2'})
                with urllib.request.urlopen(request, timeout=10) as response:
                    if response.status == 200:
                        data = response.read(AVATAR_MAX_BYTES + 1)
                        if 0 < len(data) <= AVATAR_MAX_BYTES:
                            loader = GdkPixbuf.PixbufLoader()
                            loader.write(data); loader.close()
                            if loader.get_pixbuf() is not None and path is not None:
                                path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
                                temporary = path.with_name(f'{path.name}.{os.getpid()}.tmp')
                                temporary.write_bytes(data)
                                os.replace(temporary, path)
                                ok = True
            except (OSError, ValueError, GLib.Error):
                pass
            def finish():
                with self.avatar_lock:
                    waiting = self.avatar_waiting.pop(uid, [])
                if not ok:
                    self.avatar_failed[uid] = time.monotonic()
                for wanted, callback in waiting:
                    pixbuf = self.avatar_pixbuf(uid, wanted) if ok else None
                    if pixbuf is not None:
                        try: callback(pixbuf)
                        except Exception: pass
                return False
            GLib.idle_add(finish)
        threading.Thread(target=fetch, daemon=True).start()

    def avatar_widget(self, user_id, size=48):
        image = Gtk.Image(); image.set_size_request(size, size)
        pixbuf = self.avatar_pixbuf(user_id, size)
        if pixbuf is not None:
            image.set_from_pixbuf(pixbuf)
        else:
            image.set_from_icon_name('avatar-default-symbolic', Gtk.IconSize.DIALOG)
            image.set_pixel_size(size)
            self.ensure_avatar(user_id, size, lambda pix: image.set_from_pixbuf(pix))
        return image

    def set_notification_avatar(self, note, user_id, resend):
        path = self.avatar_file(user_id)
        if path is not None and path.is_file():
            note.set_icon(Gio.FileIcon.new(Gio.File.new_for_path(str(path))))
            return
        def loaded(_pixbuf):
            cached = self.avatar_file(user_id)
            if cached is not None and cached.is_file():
                note.set_icon(Gio.FileIcon.new(Gio.File.new_for_path(str(cached))))
                resend()
        self.ensure_avatar(user_id, 96, loaded)

    def set_cached_notification_avatar(self, note, user_id):
        path = self.avatar_file(user_id)
        if path is not None and path.is_file():
            note.set_icon(Gio.FileIcon.new(Gio.File.new_for_path(str(path))))

    # ---------- sessions ----------
    def sessions_page(self):
        box = self.page(_('Sessions'), 'sessions', 'system-users-symbolic')
        self.guests = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12); box.pack_start(self.guests, False, False, 0)

    def show_sessions(self):
        self.activate()
        row = getattr(self, 'page_rows', {}).get('sessions')
        if row is not None: self.nav.select_row(row)

    def fill_sessions(self, guests, pending=None):
        pending = pending or []
        signature = json.dumps({'guests': guests, 'pending': pending}, sort_keys=True)
        if signature == self.guest_signature: return
        self.guest_signature = signature; self.clear(self.guests)
        for offer in pending:
            card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
            card.get_style_context().add_class('card'); card.get_style_context().add_class('pending-card')
            top = Gtk.Box(spacing=12); card.pack_start(top, False, False, 0)
            top.pack_start(self.avatar_widget(offer.get('user_id'), 52), False, False, 0)
            name = str(offer.get('name') or _('Remote client'))
            texts = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4); top.pack_start(texts, True, True, 0)
            title = Gtk.Label(label=name, xalign=0); title.get_style_context().add_class('heading'); texts.pack_start(title, False, False, 0)
            self.text(texts, _('Wants to connect to this PC'), 'warn')
            actions = Gtk.Box(spacing=8); top.pack_start(actions, False, False, 0)
            self.button(actions, _('Reject'), lambda a=offer.get('attempt'): self.request({'reject': a}), 'danger')
            self.button(actions, _('Approve'), lambda a=offer.get('attempt'): self.request({'approve': a}), 'primary')
            self.button(actions, _('Always allow'), lambda a=offer.get('attempt'): self.request({'always_allow': a}))
            self.guests.pack_start(card, False, False, 0)
        if not guests and not pending: self.text(self.guests, _('No client connected.'), 'dim').set_halign(Gtk.Align.CENTER)
        for guest in guests:
            card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
            card.get_style_context().add_class('card')
            top = Gtk.Box(spacing=12); card.pack_start(top, False, False, 0)
            top.pack_start(self.avatar_widget(guest.get('user_id'), 52), False, False, 0)
            name = str(guest.get('name') or _('Remote client'))
            texts = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4); top.pack_start(texts, True, True, 0)
            title = Gtk.Label(label=name, xalign=0); title.get_style_context().add_class('heading'); texts.pack_start(title, False, False, 0)
            self.text(texts, (_('Owner') if guest.get('owner') else _('Guest')) + '   ·   ' + (_('connected') if guest.get('connected') else _('connecting…')),
                      'ok' if guest.get('connected') else 'warn')
            self.button(top, _('Disconnect'), lambda ident=guest.get('id'): self.request({'kick': ident}), 'danger').set_valign(Gtk.Align.CENTER)

            perms = guest.get('perms') or {}
            toggles = Gtk.Box(spacing=14); card.pack_start(toggles, False, False, 0)
            self.text(toggles, _('Permissions:'), 'dim')
            buttons = {}
            for key, label in (('keyboard', _('Keyboard')), ('mouse', _('Mouse')), ('gamepad', _('Gamepad'))):
                btn = Gtk.CheckButton(label=label, active=bool(perms.get(key, True)))
                buttons[key] = btn
                toggles.pack_start(btn, False, False, 0)
            def send_perms(_btn, ident=guest.get('id'), controls=buttons):
                self.request({'perms': {
                    'id': ident,
                    'keyboard': controls['keyboard'].get_active(),
                    'mouse': controls['mouse'].get_active(),
                    'gamepad': controls['gamepad'].get_active(),
                }})
            for btn in buttons.values():
                btn.connect('toggled', send_perms)

            self.guests.pack_start(card, False, False, 0)
        self.guests.show_all()

    def notify_pending(self, pending):
        current = {offer.get('attempt'): offer for offer in pending if offer.get('attempt')}
        for attempt in self.pending_notified - set(current):
            self.withdraw_notification(f'pending-{attempt}')
        for attempt, offer in current.items():
            if attempt in self.pending_notified: continue
            self.pending_notified.add(attempt)
            self.show_pending_notification(offer)
        self.pending_notified &= set(current)

    def show_pending_notification(self, offer):
        attempt = offer.get('attempt')
        name = str(offer.get('name') or _('Remote client'))
        note = Gio.Notification.new(_('Connection request'))
        note.set_body(_('{} wants to connect to this PC').format(name))
        note.set_priority(Gio.NotificationPriority.HIGH)
        note.set_default_action('app.show-sessions')
        note.add_button_with_target(_('Reject'), 'app.reject', GLib.Variant('s', attempt))
        note.add_button_with_target(_('Approve'), 'app.approve', GLib.Variant('s', attempt))
        note.add_button_with_target(_('Always allow'), 'app.always-allow', GLib.Variant('s', attempt))
        notice = f'pending-{attempt}'
        def resend():
            if attempt in self.pending_notified:
                self.send_notification(notice, note)
        self.set_notification_avatar(note, offer.get('user_id'), resend)
        self.send_notification(notice, note)

    def notify_guests(self, guests):
        now = {g.get('id'): (str(g.get('name') or _('Remote client')), bool(g.get('owner')), g.get('user_id'))
               for g in guests if g.get('connected')}
        for ident, (name, owner, user_id) in now.items():
            if ident not in self.connected:
                note = Gio.Notification.new(_('Parsec client connected'))
                note.set_body(name + (_(' (owner)') if owner else ''))
                note.set_default_action('app.show')
                if isinstance(ident, int): note.add_button_with_target(_('Disconnect'), 'app.kick', GLib.Variant('i', ident))
                notice = f'guest-{ident}'
                def resend(i=ident, n=notice, message=note):
                    if i in self.connected: self.send_notification(n, message)
                self.set_notification_avatar(note, user_id, resend)
                self.send_notification(notice, note)
        for ident in self.connected - set(now):
            self.withdraw_notification(f'guest-{ident}')
            previous = self.guest_meta.get(ident) or {}
            note = Gio.Notification.new(_('Parsec client disconnected')); note.set_body(self.guest_names.get(ident, _('Remote client')))
            self.set_cached_notification_avatar(note, previous.get('user_id'))
            self.send_notification(f'left-{ident}', note)
        self.connected = set(now)
        self.guest_names.update({ident: details[0] for ident, details in now.items()})
        self.guest_meta.update({ident: {'name': details[0], 'owner': details[1], 'user_id': details[2]} for ident, details in now.items()})

    # ---------- log ----------
    def journal_page(self):
        box = self.page(_('Log'), 'journal', 'utilities-terminal-symbolic')
        bar = Gtk.Box(spacing=10); box.pack_start(bar, False, False, 0)
        self.journal_filter = Gtk.SearchEntry(placeholder_text=_('Filter…')); self.journal_filter.connect('search-changed', lambda *_a: self.load_journal())
        bar.pack_start(self.journal_filter, True, True, 0)
        self.journal_quiet = Gtk.CheckButton(label=_('Hide repetitive lines'), active=True)
        self.journal_quiet.connect('toggled', lambda *_a: self.load_journal()); bar.pack_start(self.journal_quiet, False, False, 0)
        self.journal_follow = Gtk.CheckButton(label=_('Follow')); bar.pack_start(self.journal_follow, False, False, 0)
        self.button(bar, _('Refresh'), self.load_journal)
        scroll = Gtk.ScrolledWindow(); scroll.set_size_request(-1, 520); scroll.get_style_context().add_class('journal-frame')
        box.pack_start(scroll, True, True, 0)
        self.journal_view = Gtk.TextView(editable=False, monospace=True, wrap_mode=Gtk.WrapMode.WORD_CHAR, left_margin=10, top_margin=8)
        scroll.add(self.journal_view); self.journal_scroll = scroll
        GLib.timeout_add_seconds(3, self.follow_journal)
        self.stack.connect('notify::visible-child-name', lambda *_a: self.load_journal() if self.stack.get_visible_child_name() == 'journal' else None)

    def follow_journal(self):
        if self.journal_follow.get_active() and self.window.get_visible() and self.stack.get_visible_child_name() == 'journal':
            self.load_journal()
        return True

    def load_journal(self):
        wanted = self.journal_filter.get_text().lower(); quiet = self.journal_quiet.get_active()
        noisy = ('the roster', 'suppressed', 'dual: video 1', 'guest: attempt=', 'stages ms', 'refresh over', 'serving ', 'too_large=', 'convert=')
        def done(code, output):
            lines = [l[:400] for l in output.splitlines()
                     if (not wanted or wanted in l.lower()) and not (quiet and any(n in l for n in noisy))]
            self.journal_view.get_buffer().set_text('\n'.join(lines[-400:]) or _('No lines.'))
            adj = self.journal_scroll.get_vadjustment(); GLib.idle_add(lambda: adj.set_value(adj.get_upper()) or False)
        background_call(lambda: service_logs(recent=False, lines=1500), done)

    # ---------- settings ----------
    def settings_page(self):
        box = self.page(_('Settings'), 'settings', 'preferences-system-symbolic')
        self.settings_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=16); box.pack_start(self.settings_box, False, False, 0)
        self.fill_settings()

    def fill_settings(self):
        self.loading = True; self.clear(self.settings_box)
        language = self.card(self.settings_box, _('Language'), _('The window restarts in the chosen language.'))
        choice = Gtk.ComboBoxText(halign=Gtk.Align.START)
        for code, label in i18n.LANGUAGES.items(): choice.append(code, label)
        choice.set_active_id(i18n.LANGUAGE); choice.connect('changed', lambda c: self.switch_language(c.get_active_id()))
        language.pack_start(choice, False, False, 0)

        host = self.card(self.settings_box, _('Host'))
        grid = Gtk.Grid(column_spacing=16, row_spacing=10); host.pack_start(grid, False, False, 0)
        name = Gtk.Entry(text=self.config['name']); name.connect('changed', lambda e: self.change('name', e.get_text()))
        self.row(grid, 0, _('PC name'), name)
        guests = Gtk.Switch(active=self.config['allow_guests'], halign=Gtk.Align.START)
        guests.connect('notify::active', lambda s, _p: self.change('allow_guests', s.get_active()))
        self.row(grid, 1, _('Allow Parsec guests'), guests)
        approve = Gtk.Switch(active=self.config.get('approve_guests', False), halign=Gtk.Align.START)
        approve.connect('notify::active', lambda s, _p: self.change('approve_guests', s.get_active()))
        self.row(grid, 2, _('Approve guests before they connect'), approve)

        clip = self.card(self.settings_box, _('Clipboard'), _('Text only, owner only. Takes effect immediately, no restart.'))
        switch = Gtk.Switch(active=self.state.get('clipboard_ready', False) or self.clipboard_enabled(), halign=Gtk.Align.START)
        switch.connect('notify::active', lambda s, _p: self.toggle_clipboard(s.get_active()))
        line = Gtk.Box(spacing=12); line.pack_start(Gtk.Label(label=_('Sync with my client')), False, False, 0); line.pack_start(switch, False, False, 0)
        clip.pack_start(line, False, False, 0)

        account = self.card(self.settings_box, _('Parsec account'), _('Sign in to make this PC reachable in Parsec.'))
        line = Gtk.Box(spacing=10); account.pack_start(line, False, False, 0)
        self.button(line, _('Sign in'), lambda: self.terminal(['sudo', 'open-parsec-login', '--install']))
        self.button(line, _('Open the Parsec client'), self.open_parsec)

        rights = self.card(self.settings_box, _('Password-free actions'))
        if Path(HELPER).exists():
            self.text(rights, _('Active: settings, service and custom resolutions work without a password.'), 'ok')
        else:
            self.text(rights, _('Inactive: each action opens a terminal for your password. A one-time install fixes that.'), 'warn')
        self.settings_box.show_all(); self.loading = False

    def switch_language(self, code):
        if self.loading or not code or code == i18n.LANGUAGE: return
        i18n.save_language(code)
        os.execv(sys.executable, [sys.executable, os.path.abspath(__file__)])

    def clipboard_enabled(self):
        if not shutil.which('systemctl') or not os.path.isdir('/run/systemd/system'):
            return False
        return run(['systemctl', '--user', 'is-enabled', '--quiet', 'openparsec-clipboard.service'], 4)[0] == 0

    def toggle_clipboard(self, active):
        if self.loading: return
        if not shutil.which('systemctl') or not os.path.isdir('/run/systemd/system'):
            self.tell(_('Could not change the clipboard.')); return
        code, _out = run(['systemctl', '--user', 'enable' if active else 'disable', '--now', 'openparsec-clipboard.service'], 10)
        self.tell(_('Clipboard updated.') if code == 0 else _('Could not change the clipboard.'))

    def open_parsec(self):
        if Path('/usr/bin/parsecd').exists(): subprocess.Popen(['/usr/bin/parsecd'])
        else: self.tell(_('The official Parsec client is not installed.'))

    # ---------- live state ----------
    def render(self, online, state):
        self.online = online; self.state = state
        guests = state.get('guests', [])
        owner = any(g.get('owner') and g.get('connected') for g in guests)
        text = (_('Online  ·  {} session(s)').format(len(guests)) if guests else _('Online  ·  waiting for a client')) if online else _('Service stopped or unreachable')
        self.header.set_subtitle(text); self.status.set_text(text)
        self.status.get_style_context().remove_class('ok'); self.status.get_style_context().remove_class('off')
        self.status.get_style_context().add_class('ok' if online else 'off')
        self.service_button.set_label(_('Stop') if online else _('Start'))
        clip = (_('active with the owner') if owner else _('ready')) if state.get('clipboard_ready') and online else _('inactive')
        self.clip_status.set_text(_('Clipboard: {}').format(clip))
        second = state.get('secondary') or {}
        for labels, feed in zip(self.screen_cards, (state, second)):
            w, h = feed.get('width'), feed.get('height')
            if not online: result = _('Offline')
            elif not feed: result = _('Not streamed')
            elif not guests or (feed is second and not owner): result = _('Waiting')
            elif w and h and feed.get('fps') and feed.get('codec'): result = f"{w} × {h}  ·  {feed['fps']} FPS  ·  {feed['codec'].upper()}"
            else: result = _('Connecting…')
            labels['live'].set_text(result)
        pending = state.get('pending') or []
        self.fill_sessions(guests, pending)
        self.notify_pending(pending if online else [])
        if online and self.seen_state:
            self.notify_guests(guests)
        elif online:
            current = [g for g in guests if g.get('connected')]
            self.connected = {g.get('id') for g in current}
            self.guest_names = {g.get('id'): str(g.get('name') or _('Remote client')) for g in current}
            self.guest_meta = {g.get('id'): g for g in current}
            self.seen_state = True
        self.tray_status.set_label(text + (_('  ·  dual screen') if second and owner else ''))
        self.tray_service.set_label(_('Stop the service') if online else _('Start the service'))
        self.lib.app_indicator_set_icon_full(self.indicator, os.fsencode(LOGO), text.encode())

    # ---------- tray ----------
    def tray(self):
        self.lib = ctypes.CDLL('libayatana-appindicator3.so.1')
        self.lib.app_indicator_new.argtypes = [ctypes.c_char_p, ctypes.c_char_p, ctypes.c_int]; self.lib.app_indicator_new.restype = ctypes.c_void_p
        self.lib.app_indicator_set_status.argtypes = [ctypes.c_void_p, ctypes.c_int]
        self.lib.app_indicator_set_menu.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
        self.lib.app_indicator_set_icon_full.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_char_p]
        ctypes.pythonapi.PyCapsule_GetPointer.argtypes = [ctypes.py_object, ctypes.c_char_p]; ctypes.pythonapi.PyCapsule_GetPointer.restype = ctypes.c_void_p
        self.indicator = self.lib.app_indicator_new(b'open-parsec', os.fsencode(LOGO), 0); self.lib.app_indicator_set_status(self.indicator, 1)
        self.menu = Gtk.Menu()
        self.tray_status = Gtk.MenuItem(label='Open Parsec'); self.tray_status.set_sensitive(False); self.menu.append(self.tray_status)
        self.menu.append(Gtk.SeparatorMenuItem())
        profiles = Gtk.MenuItem(label=_('Profiles')); self.profile_menu = Gtk.Menu(); profiles.set_submenu(self.profile_menu); self.menu.append(profiles)
        self.fill_profile_menu()
        self.tray_service = Gtk.MenuItem(label=_('Start the service')); self.tray_service.connect('activate', lambda *_a: self.toggle_service()); self.menu.append(self.tray_service)
        self.menu.append(Gtk.SeparatorMenuItem())
        for title, callback in [(_('Show Open Parsec'), lambda: self.activate()), (_('Parsec client'), self.open_parsec), (_('Quit'), self.quit)]:
            item = Gtk.MenuItem(label=title); item.connect('activate', lambda _i, fn=callback: fn()); self.menu.append(item)
        self.menu.show_all()
        self.lib.app_indicator_set_menu(self.indicator, ctypes.pythonapi.PyCapsule_GetPointer(self.menu.__gpointer__, None))

    def fill_profile_menu(self):
        self.clear(self.profile_menu)
        for name in self.profiles():
            item = Gtk.MenuItem(label=self.profile_label(name)); item.connect('activate', lambda _i, n=name: self.apply_profile(n)); self.profile_menu.append(item)
        self.profile_menu.show_all()


if __name__ == '__main__':
    GLib.set_prgname('org.openparsec.Desktop')
    GLib.set_application_name('Open Parsec')
    Gtk.Window.set_default_icon_name('org.openparsec.Desktop')
    App().run()
