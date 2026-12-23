import importlib.util
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock

CONTROL_DIR = Path(__file__).resolve().parents[2] / 'apps/control'
if str(CONTROL_DIR) not in sys.path:
    sys.path.insert(0, str(CONTROL_DIR))

spec = importlib.util.spec_from_file_location('desktop_app', CONTROL_DIR / 'desktop_app.py')
desktop_app = importlib.util.module_from_spec(spec)
spec.loader.exec_module(desktop_app)


class FakeGdkWindow:
    def __init__(self, state):
        self.state = state

    def get_state(self):
        return self.state


class FakeWindow:
    def __init__(self, active=False, state=0, display_name=':0'):
        self.active = active
        self.gdk_window = FakeGdkWindow(state)
        self.display_name = display_name

    def get_display(self):
        display_name = self.display_name

        class Display:
            def get_name(self):
                return display_name

        return Display()

    def get_window(self):
        return self.gdk_window

    def is_active(self):
        return self.active


class HelperTests(unittest.TestCase):
    def test_sidebar_css_is_on_the_left(self):
        css = desktop_app.build_css('violet').decode()
        sidebar = css.split('.sidebar {', 1)[1].split('}', 1)[0]
        self.assertIn('border-right: 1px solid', sidebar)
        self.assertNotIn('border-left: 1px solid', sidebar)
        nav_row = css.split('.nav row {', 1)[1].split('}', 1)[0]
        self.assertIn('border-left: 3px solid transparent', nav_row)
        selected = css.split('.nav row:selected {', 1)[1].split('}', 1)[0]
        self.assertIn('linear-gradient(90deg', selected)
        self.assertIn('border-left: 3px solid', selected)

    def test_initial_window_size_fits_small_screens(self):
        self.assertEqual(desktop_app.initial_window_size(0, 0), (1180, 800))
        self.assertEqual(desktop_app.initial_window_size(1366, 768), (1180, 668))
        self.assertEqual(desktop_app.initial_window_size(1024, 768), (944, 668))
        self.assertEqual(desktop_app.initial_window_size(640, 480), (820, 520))

    def test_ellipsize_combo_sets_cell_properties(self):
        class Cell:
            def __init__(self):
                self.props = {}
            def set_property(self, name, value):
                self.props[name] = value
        class Combo:
            def __init__(self):
                self.cells = [Cell(), Cell()]
            def get_cells(self):
                return self.cells
        combo = desktop_app.ellipsize_combo(Combo(), 24)
        for cell in combo.cells:
            self.assertEqual(cell.props['ellipsize'], desktop_app.Pango.EllipsizeMode.END)
            self.assertEqual(cell.props['max-width-chars'], 24)

    def test_narrow_layout_threshold(self):
        self.assertTrue(desktop_app.is_narrow_layout(899, 900))
        self.assertFalse(desktop_app.is_narrow_layout(900, 900))
        self.assertFalse(desktop_app.is_narrow_layout(0, 900))

    def test_iconify_ignored_detects_wayland_and_x11(self):
        iconified = int(desktop_app.Gdk.WindowState.ICONIFIED)
        self.assertTrue(desktop_app.iconify_ignored(FakeWindow(active=True), True))
        self.assertFalse(desktop_app.iconify_ignored(FakeWindow(active=False), True))
        self.assertTrue(desktop_app.iconify_ignored(FakeWindow(state=0), False))
        self.assertFalse(desktop_app.iconify_ignored(FakeWindow(state=iconified), False))

    def test_is_wayland_window_uses_display_name(self):
        self.assertTrue(desktop_app.is_wayland_window(FakeWindow(display_name='wayland-0')))
        self.assertFalse(desktop_app.is_wayland_window(FakeWindow(display_name=':0')))
        with mock.patch.dict(os.environ, {'WAYLAND_DISPLAY': 'wayland-1'}, clear=True):
            self.assertTrue(desktop_app.is_wayland_window(FakeWindow(display_name='')))
        with mock.patch.dict(os.environ, {}, clear=True):
            self.assertFalse(desktop_app.is_wayland_window(FakeWindow(display_name='')))

    def test_terminal_command_flags(self):
        argv = ['sudo', 'open-parsec-login', '--install']
        self.assertEqual(desktop_app.terminal_command('/usr/bin/wezterm', argv),
                         ['/usr/bin/wezterm', 'start', '--', *argv])
        self.assertEqual(desktop_app.terminal_command('/usr/bin/gnome-terminal', argv),
                         ['/usr/bin/gnome-terminal', '--', *argv])
        self.assertEqual(desktop_app.terminal_command('/usr/bin/kgx', argv),
                         ['/usr/bin/kgx', '--', *argv])
        self.assertEqual(desktop_app.terminal_command('/usr/bin/xfce4-terminal', argv),
                         ['/usr/bin/xfce4-terminal', '-x', *argv])
        self.assertEqual(desktop_app.terminal_command('/usr/bin/mate-terminal', argv),
                         ['/usr/bin/mate-terminal', '-x', *argv])
        for name in ('konsole', 'qterminal', 'lxterminal', 'alacritty', 'kitty', 'foot', 'urxvt', 'st', 'xterm'):
            self.assertEqual(desktop_app.terminal_command('/usr/bin/' + name, argv),
                             ['/usr/bin/' + name, '-e', *argv])

    def test_new_strings_have_spanish_and_french_translations(self):
        for text in ('Minimize',
                     'Minimized. Restore it from the tray or by opening Open Parsec again.',
                     'Minimized. Open Open Parsec again to restore the window.',
                     'Custom resolutions need GNOME or niri (Mutter DisplayConfig); they are not available with this desktop.'):
            self.assertIn(text, desktop_app.i18n.SPANISH)
            self.assertIn(text, desktop_app.i18n.FRENCH)


if __name__ == '__main__':
    unittest.main()
