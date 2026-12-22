import importlib.util
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest import mock

spec = importlib.util.spec_from_file_location(
    'theme', Path(__file__).resolve().parents[2] / 'apps/control/theme.py')
theme = importlib.util.module_from_spec(spec)
spec.loader.exec_module(theme)


def app_palette(primary='#f9b6ae', background='#150e0e', mode='dark'):
    return {
        'primary': primary, 'on_primary': '#61332f', 'secondary': '#e7bdb8', 'tertiary': '#edbe84',
        'background': background, 'on_background': '#f9e0dd', 'surface': background,
        'app_accent': primary, 'app_on_accent': '#61332f', 'app_background': background,
        'app_window_bg': background, 'app_card_bg': '#1a1110', 'app_view_bg': background,
        'app_sidebar_bg': background, 'app_headerbar_bg': background, 'app_surface_elevated': '#221716',
        'app_surface_hover': '#271d1c', 'app_surface_active': '#322726', 'app_border': '#84716f',
        'app_border_subtle': '#554442', 'app_foreground': '#f9e0dd', 'app_on_surface': '#bca6a3',
        'app_subtext': '#94817e', 'app_success': '#acd370', 'app_warning': '#ffb874',
        'app_error': '#f97386', 'app_dialog_bg': '#291d1b', 'app_popover_bg': '#221716',
    }


class ThemeTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.env = {
            'HOME': str(self.root), 'XDG_CONFIG_HOME': str(self.root / 'config'),
            'XDG_STATE_HOME': str(self.root / 'state'), 'XDG_CACHE_HOME': str(self.root / 'cache'),
            'XDG_DATA_HOME': str(self.root / 'data'),
        }
        self.patch = mock.patch.dict(os.environ, self.env)
        self.patch.start()
        self.generated = self.root / 'state' / 'quickshell' / 'user' / 'generated'
        self.generated.mkdir(parents=True)

    def tearDown(self):
        self.patch.stop()
        self.temp.cleanup()

    def write(self, path, data):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data) if not isinstance(data, str) else data)

    def test_no_palette_returns_none(self):
        self.assertIsNone(theme.load_palette())

    def test_inir_app_palette_wins_and_keeps_metadata(self):
        self.write(self.generated / 'app-palette.json', app_palette())
        self.write(self.generated / 'colors.json', {'primary': '#ff0000', 'background': '#000000'})
        self.write(self.generated / 'theme-meta.json', {
            'mode': 'dark', 'source_path': '/home/someone/Pictures/wallpaper.jpg'})
        palette = theme.load_palette()
        self.assertEqual(palette['source'], 'iNiR')
        self.assertEqual(palette['source_file'], 'app-palette.json')
        self.assertEqual(palette['accent'], '#f9b6ae')
        self.assertEqual(palette['on_accent'], '#61332f')
        self.assertEqual(palette['surface'], '#1a1110')
        self.assertEqual(palette['wallpaper_name'], 'wallpaper.jpg')
        self.assertEqual(palette['mode'], 'dark')

    def test_colors_json_fallback_derives_surfaces(self):
        self.write(self.generated / 'colors.json', {
            'primary': '#f9b6ae', 'on_primary': '#61332f', 'secondary': '#e7bdb8', 'tertiary': '#edbe84',
            'background': '#130c0c', 'on_background': '#f9e0dd', 'surface': '#130c0c',
            'surface_container_low': '#1a1110', 'surface_container': '#221716',
            'surface_container_high': '#291d1b', 'outline': '#84716f', 'outline_variant': '#554442',
        })
        palette = theme.load_palette()
        self.assertEqual(palette['source_file'], 'colors.json')
        self.assertEqual(palette['surface'], '#1a1110')
        self.assertEqual(palette['elevated'], '#221716')
        self.assertEqual(palette['on_accent'], '#61332f')
        self.assertEqual(palette['mode'], 'dark')

    def test_light_palette_detected_from_background(self):
        self.write(self.generated / 'colors.json', {
            'primary': '#7d2d20', 'on_primary': '#ffffff', 'background': '#fff8f6',
            'on_background': '#201a19', 'surface': '#fff8f6'})
        palette = theme.load_palette()
        self.assertEqual(palette['mode'], 'light')
        self.assertEqual(palette['on_accent'], '#ffffff')

    def test_matugen_configured_nested_output_is_flattened(self):
        output = self.root / 'cache' / 'matugen' / 'openparsec-colors.json'
        self.write(output, {'colors': {
            'primary': {'dark': {'hex': '#80d5c0'}, 'light': {'hex': '#006b5c'}},
            'on_primary': {'dark': {'hex': '#00382f'}, 'light': {'hex': '#ffffff'}},
            'background': {'dark': {'hex': '#0f1513'}, 'light': {'hex': '#f5fbf8'}},
            'surface': {'dark': {'hex': '#0f1513'}, 'light': {'hex': '#f5fbf8'}},
            'on_surface': {'dark': {'hex': '#dfe4e0'}, 'light': {'hex': '#171d1b'}},
        }})
        self.write(self.root / 'config' / 'matugen' / 'config.toml',
                   "[templates]\ncolors = { input_path = 'colors.json', output_path = '%s' }\n" % output)
        palette = theme.load_palette()
        self.assertEqual(palette['source'], 'matugen')
        self.assertEqual(palette['primary'], '#80d5c0')
        self.assertEqual(palette['accent'], '#80d5c0')
        self.assertEqual(palette['mode'], 'dark')

    def test_matugen_manifest_json_output_is_read(self):
        output = self.root / 'cache' / 'matugen' / 'palette.json'
        self.write(output, {
            'primary': '#a0c4ff', 'on_primary': '#102040', 'background': '#0a1020',
            'on_background': '#e0e8ff', 'surface': '#0a1020'})
        self.write(self.root / 'config' / 'matugen' / 'templates.json', {'templates': [
            {'name': 'gtk3', 'input': 'gtk.css', 'output': str(self.root / 'config' / 'gtk-3.0' / 'gtk.css')},
            {'name': 'openparsec', 'input': 'colors.json', 'output': str(output)},
        ]})
        palette = theme.load_palette()
        self.assertEqual(palette['source'], 'matugen')
        self.assertEqual(palette['primary'], '#a0c4ff')

    def test_gtk_css_is_last_resort(self):
        self.write(self.root / 'config' / 'gtk-3.0' / 'gtk.css',
                   '@define-color accent_color #ff8800;\n@define-color accent_fg_color #201000;\n'
                   '@define-color window_bg_color #14100c;\n@define-color window_fg_color #f5ede5;\n')
        palette = theme.load_palette()
        self.assertEqual(palette['source'], 'GTK')
        self.assertEqual(palette['primary'], '#ff8800')
        self.assertEqual(palette['background'], '#14100c')
        self.assertEqual(palette['on_accent'], '#201000')

    def test_signature_changes_when_generated_palette_changes(self):
        self.write(self.generated / 'colors.json', {'primary': '#112233', 'background': '#000000'})
        first = theme.palette_signature()
        self.write(self.generated / 'colors.json', {'primary': '#445566', 'background': '#000000'})
        second = theme.palette_signature()
        self.assertNotEqual(first, second)

    def test_color_parser_rejects_garbage(self):
        self.assertEqual(theme.color('F9B6AE'), '#f9b6ae')
        self.assertEqual(theme.color('#F9B6AEFF'), '#f9b6ae')
        self.assertIsNone(theme.color('{{colors.primary.default.hex}}'))
        self.assertIsNone(theme.color(None))


if __name__ == '__main__':
    unittest.main()
