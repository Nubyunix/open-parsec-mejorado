import importlib.util
import json
import os
from pathlib import Path
import unittest
from unittest import mock

spec = importlib.util.spec_from_file_location(
    'displays', Path(__file__).resolve().parents[2] / 'apps/control/displays.py')
displays = importlib.util.module_from_spec(spec)
spec.loader.exec_module(displays)


KSCREEN = {
    'outputs': [
        {'id': 1, 'name': 'DP-1', 'connected': True, 'enabled': True, 'priority': 1,
         'pos': {'x': 0, 'y': 0}, 'scale': 1.0, 'rotation': 1, 'currentModeId': '2',
         'preferredModes': ['2'],
         'modes': [
             {'id': '1', 'name': '1920x1080@60', 'size': {'width': 1920, 'height': 1080}, 'refreshRate': 60.0},
             {'id': '2', 'name': '2560x1440@144', 'size': {'width': 2560, 'height': 1440}, 'refreshRate': 143.998},
         ]},
        {'id': 2, 'name': 'HDMI-A-1', 'connected': True, 'enabled': True, 'priority': 2,
         'pos': {'x': 2560, 'y': 0}, 'scale': 1.0, 'currentModeId': '10', 'preferredModes': ['10'],
         'modes': [
             {'id': '10', 'name': '1920x1080@60', 'size': {'width': 1920, 'height': 1080}, 'refreshRate': 60.0},
         ]},
        {'id': 3, 'name': 'DP-2', 'connected': False, 'enabled': True, 'modes': []},
    ],
}

WLR_JSON = [
    {'name': 'DP-1', 'description': 'Dell Inc. DELL U2720Q (DP-1)', 'enabled': True,
     'position': {'x': 0, 'y': 0}, 'scale': 1.0, 'transform': 'normal', 'adaptive_sync': False,
     'modes': [
         {'width': 2560, 'height': 1440, 'refresh': 59.951, 'preferred': True, 'current': True},
         {'width': 1920, 'height': 1080, 'refresh': 60.0, 'preferred': False, 'current': False},
     ]},
    {'name': 'HDMI-A-1', 'description': 'ASUSTek VG249', 'enabled': True,
     'position': {'x': 2560, 'y': 0}, 'scale': 1.0, 'transform': 'normal', 'adaptive_sync': False,
     'modes': [
         {'width': 1920, 'height': 1080, 'refresh': 60.0, 'preferred': True, 'current': True},
     ]},
    {'name': 'DP-2', 'enabled': False, 'modes': []},
]

WLR_TEXT = '''DP-1 "Dell Inc. DELL U2720Q (DP-1)"
  Physical size: 600x340 mm
  Enabled: yes
  Modes:
    2560x1440 px, 59.951000 Hz (preferred, current)
    1920x1080 px, 60.000000 Hz
  Position: 0,0
  Transform: normal
  Scale: 1.000000
HDMI-A-1 "ASUSTek VG249"
  Enabled: yes
  Modes:
    1920x1080 px, 60.000000 Hz (preferred, current)
  Position: 2560,0
  Transform: 90
  Scale: 1.000000
DP-2 "Off"
  Enabled: no
  Modes:
    1920x1080 px, 60.000000 Hz
'''

XRANDR_TEXT = '''Screen 0: minimum 8 x 8, current 4480 x 1440, maximum 32767 x 32767
DP-1 connected primary 2560x1440+0+0 (normal left inverted right x axis y axis) 597mm x 336mm
   2560x1440     143.91*+  60.00
   1920x1080     60.00    59.94
HDMI-A-1 connected 1920x1080+2560+0 (normal left inverted right x axis y axis) 527mm x 296mm
   1920x1080     60.00*+  50.00
DP-2 disconnected (normal left inverted right x axis y axis)
'''

MUTTER_STATE = (
    0,
    [(('HDMI-A-1', 'ASUSTek COMPUTER INC', 'VG249QL3A', 'serial'),
      [('1920x1080@60.000', 1920, 1080, 60.0, 1.0, [1.0], {'is-preferred': True}),
       ('1920x1080@144.000', 1920, 1080, 144.0, 1.0, [1.0], {'is-current': True})],
      {'display-name': 'VG249QL3A'})],
    [[0, 0, 1.0, 0, True, [['HDMI-A-1', '1920x1080@144.000']], {}]],
    {'layout-mode': 1},
)


class DisplayParseTests(unittest.TestCase):
    def test_mutter_state_is_parsed(self):
        monitors = displays.mutter_monitors(MUTTER_STATE)
        self.assertEqual(len(monitors), 1)
        self.assertEqual(monitors[0]['connector'], 'HDMI-A-1')
        self.assertEqual(monitors[0]['name'], 'VG249QL3A')
        self.assertEqual(monitors[0]['current']['id'], '1920x1080@144.000')
        self.assertTrue(monitors[0]['modes'][0]['preferred'])
        self.assertEqual(displays.current_config(MUTTER_STATE),
                         [[0, 0, 1.0, 0, True, [['HDMI-A-1', '1920x1080@144.000', {}]]]])

    def test_kscreen_json_is_parsed(self):
        monitors = displays.kscreen_monitors(KSCREEN)
        self.assertEqual([m['connector'] for m in monitors], ['DP-1', 'HDMI-A-1'])
        dp1 = monitors[0]
        self.assertEqual(dp1['current']['id'], '2560x1440@143.998')
        self.assertTrue(dp1['current']['preferred'])
        self.assertTrue(dp1['primary'])
        self.assertEqual(dp1['pos'], (0, 0))
        self.assertEqual([m['id'] for m in dp1['modes']], ['1920x1080@60.000', '2560x1440@143.998'])
        self.assertEqual(monitors[1]['pos'], (2560, 0))
        self.assertFalse(monitors[1]['primary'])
        self.assertEqual(displays._snapshot_from_monitors(monitors), [
            [0, 0, 1.0, 0, True, [['DP-1', '2560x1440@143.998', {}]]],
            [2560, 0, 1.0, 0, False, [['HDMI-A-1', '1920x1080@60.000', {}]]],
        ])

    def test_wlr_randr_json_is_parsed(self):
        monitors = displays.parse_wlr_json(WLR_JSON)
        self.assertEqual([m['connector'] for m in monitors], ['DP-1', 'HDMI-A-1'])
        self.assertEqual(monitors[0]['name'], 'Dell Inc. DELL U2720Q (DP-1)')
        self.assertEqual(monitors[0]['current']['id'], '2560x1440@59.951')
        self.assertEqual(monitors[0]['pos'], (0, 0))
        self.assertEqual(monitors[1]['pos'], (2560, 0))

    def test_wlr_randr_text_is_parsed(self):
        monitors = displays.parse_wlr_text(WLR_TEXT)
        self.assertEqual([m['connector'] for m in monitors], ['DP-1', 'HDMI-A-1'])
        self.assertEqual(monitors[0]['current']['id'], '2560x1440@59.951')
        self.assertEqual(monitors[0]['modes'][0]['id'], '2560x1440@59.951')
        self.assertEqual(monitors[0]['modes'][1]['id'], '1920x1080@60.000')
        self.assertEqual(monitors[1]['turn'], 1)
        self.assertEqual(monitors[1]['pos'], (2560, 0))

    def test_duplicate_modes_keep_the_current_one(self):
        data = {'outputs': [{'id': 1, 'name': 'DP-1', 'connected': True, 'priority': 1,
                             'pos': {'x': 0, 'y': 0}, 'scale': 1.0, 'currentModeId': '2',
                             'modes': [
                                 {'id': '1', 'size': {'width': 1920, 'height': 1080}, 'refreshRate': 60.0},
                                 {'id': '2', 'size': {'width': 1920, 'height': 1080}, 'refreshRate': 60.0001},
                             ]}]}
        monitors = displays.kscreen_monitors(data)
        self.assertEqual(len(monitors[0]['modes']), 1)
        self.assertEqual(monitors[0]['current']['id'], '1920x1080@60.000')
        self.assertTrue(monitors[0]['modes'][0]['current'])
        wlr = [{'name': 'DP-1', 'enabled': True, 'position': {'x': 0, 'y': 0},
                'modes': [{'width': 1920, 'height': 1080, 'refresh': 60.0},
                          {'width': 1920, 'height': 1080, 'refresh': 60.0001, 'current': True}]}]
        monitors = displays.parse_wlr_json(wlr)
        self.assertEqual(monitors[0]['current']['id'], '1920x1080@60.000')
        xrandr = ('DP-1 connected 1920x1080+0+0 (normal left inverted right x axis y axis) 500mm x 300mm\n'
                  '   1920x1080     60.00    60.00*+\n')
        monitors = displays.parse_xrandr(xrandr)
        self.assertEqual(len(monitors[0]['modes']), 1)
        self.assertEqual(monitors[0]['current']['id'], '1920x1080@60.000')
        self.assertTrue(monitors[0]['current']['preferred'])

    def test_xrandr_rotated_output_is_detected(self):
        text = ('DP-1 connected left 1080x1920+0+0 (normal left inverted right x axis y axis) 500mm x 300mm\n'
                '   1920x1080     60.00*+\n')
        monitors = displays.parse_xrandr(text)
        self.assertEqual(monitors[0]['turn'], 1)
        self.assertEqual(monitors[0]['pos'], (0, 0))

    def test_mirrored_outputs_share_a_logical_monitor(self):
        monitors = [{'connector': 'DP-1', 'pos': (0, 0), 'scale': 1.0, 'turn': 0, 'primary': True,
                     'current': {'id': '1920x1080@60.000'},
                     'modes': [{'id': '1920x1080@60.000', 'width': 1920, 'height': 1080},
                               {'id': '1280x720@60.000', 'width': 1280, 'height': 720}]},
                    {'connector': 'HDMI-A-1', 'pos': (0, 0), 'scale': 1.0, 'turn': 0, 'primary': False,
                     'current': {'id': '1920x1080@60.000'},
                     'modes': [{'id': '1920x1080@60.000', 'width': 1920, 'height': 1080},
                               {'id': '1280x720@60.000', 'width': 1280, 'height': 720}]}]
        snapshot = displays._snapshot_from_monitors(monitors)
        self.assertEqual(len(snapshot), 1)
        self.assertEqual([spec[0] for spec in snapshot[0][5]], ['DP-1', 'HDMI-A-1'])
        self.assertTrue(snapshot[0][4])
        with mock.patch.object(displays, 'monitors', return_value=monitors), \
                mock.patch.object(displays, 'snapshot', return_value=snapshot):
            with self.assertRaises(ValueError):
                displays.with_modes({'DP-1': '1280x720@60.000'})

    def test_xrandr_query_is_parsed(self):
        monitors = displays.parse_xrandr(XRANDR_TEXT)
        self.assertEqual([m['connector'] for m in monitors], ['DP-1', 'HDMI-A-1'])
        dp1 = monitors[0]
        self.assertTrue(dp1['primary'])
        self.assertEqual(dp1['current']['id'], '2560x1440@143.910')
        self.assertTrue(dp1['current']['preferred'])
        self.assertEqual([m['id'] for m in dp1['modes']],
                         ['2560x1440@143.910', '2560x1440@60.000', '1920x1080@60.000', '1920x1080@59.940'])
        hdmi = monitors[1]
        self.assertFalse(hdmi['primary'])
        self.assertEqual(hdmi['pos'], (2560, 0))
        self.assertEqual(hdmi['current']['id'], '1920x1080@60.000')
        self.assertTrue(hdmi['current']['preferred'])


class BackendTests(unittest.TestCase):
    def setUp(self):
        displays.reset_backend()

    def tearDown(self):
        displays.reset_backend()

    def test_kscreen_apply_uses_kscreen_doctor_syntax(self):
        calls = []

        def fake_run(argv, timeout=5):
            calls.append(argv)
            if argv == ['kscreen-doctor', '--json']:
                return 0, json.dumps(KSCREEN), ''
            return 0, '', ''

        config = [[0, 0, 1.0, 0, True, [['DP-1', '1920x1080@60.000', {}]]],
                  [2560, 0, 1.0, 0, False, [['HDMI-A-1', '1920x1080@60.000', {}]]]]
        with mock.patch.object(displays, '_run', side_effect=fake_run):
            displays.KScreenBackend().apply(config, displays.TEMPORARY)
        self.assertEqual(calls[-1], ['kscreen-doctor', 'output.DP-1.mode.1'])

    def test_kscreen_with_modes_shifts_right_screen(self):
        calls = []

        def fake_run(argv, timeout=5):
            calls.append(argv)
            if argv == ['kscreen-doctor', '--json']:
                return 0, json.dumps(KSCREEN), ''
            return 0, '', ''

        backend = displays.KScreenBackend()
        with mock.patch.object(displays, '_backend', return_value=backend), \
                mock.patch.object(displays, '_run', side_effect=fake_run):
            config = displays.with_mode('DP-1', '1920x1080@60.000')
            self.assertEqual(config[0][5][0][1], '1920x1080@60.000')
            self.assertEqual(config[1][0], 1920)
            displays.apply(config, displays.TEMPORARY)
        self.assertEqual(calls[-1], ['kscreen-doctor', 'output.DP-1.mode.1',
                                     'output.HDMI-A-1.position.1920,0'])

    def test_wlr_randr_falls_back_to_text_output(self):
        calls = []

        def fake_run(argv, timeout=5):
            calls.append(argv)
            if argv == ['wlr-randr', '--json']:
                return 1, '', "wlr-randr: unrecognized option '--json'"
            if argv == ['wlr-randr']:
                return 0, WLR_TEXT, ''
            return 0, '', ''

        with mock.patch.object(displays, '_run', side_effect=fake_run):
            monitors = displays.WlrRandrBackend().monitors()
        self.assertEqual(calls, [['wlr-randr', '--json'], ['wlr-randr']])
        self.assertEqual(monitors[0]['current']['id'], '2560x1440@59.951')

    def test_wlr_randr_apply_uses_mode_and_pos(self):
        calls = []

        def fake_run(argv, timeout=5):
            calls.append(argv)
            if argv == ['wlr-randr', '--json']:
                return 0, json.dumps(WLR_JSON), ''
            return 0, '', ''

        config = [[0, 0, 1.0, 0, False, [['DP-1', '1920x1080@60.000', {}]]],
                  [1920, 0, 1.0, 0, False, [['HDMI-A-1', '1920x1080@60.000', {}]]]]
        with mock.patch.object(displays, '_run', side_effect=fake_run):
            displays.WlrRandrBackend().apply(config, displays.TEMPORARY)
        self.assertEqual(calls[-1], ['wlr-randr', '--output', 'DP-1', '--mode', '1920x1080@60.000',
                                     '--output', 'HDMI-A-1', '--pos', '1920,0'])

    def test_xrandr_apply_uses_mode_rate_and_pos(self):
        calls = []

        def fake_run(argv, timeout=5):
            calls.append(argv)
            if argv == ['xrandr', '--query']:
                return 0, XRANDR_TEXT, ''
            return 0, '', ''

        config = [[0, 0, 1.0, 0, True, [['DP-1', '1920x1080@60.000', {}]]],
                  [1920, 0, 1.0, 0, False, [['HDMI-A-1', '1920x1080@60.000', {}]]]]
        with mock.patch.object(displays, '_run', side_effect=fake_run):
            displays.XrandrBackend().apply(config, displays.TEMPORARY)
        self.assertEqual(calls[-1], ['xrandr', '--output', 'DP-1', '--mode', '1920x1080', '--rate', '60',
                                     '--output', 'HDMI-A-1', '--pos', '1920x0'])

    def test_with_modes_rejects_unknown_and_unavailable(self):
        monitors = [{'connector': 'DP-1', 'current': {'id': '1920x1080@60.000', 'width': 1920, 'height': 1080},
                     'modes': [{'id': '1920x1080@60.000', 'width': 1920, 'height': 1080}]}]
        snapshot = [[0, 0, 1.0, 0, True, [['DP-1', '1920x1080@60.000', {}]]]]
        with mock.patch.object(displays, 'monitors', return_value=monitors), \
                mock.patch.object(displays, 'snapshot', return_value=snapshot):
            with self.assertRaises(ValueError):
                displays.with_modes({'NOPE': '1920x1080@60.000'})
            with self.assertRaises(ValueError):
                displays.with_modes({'DP-1': '800x600@60.000'})

    def test_with_modes_rejects_mirrored_screens(self):
        monitors = [{'connector': 'DP-1', 'current': {'id': 'a', 'width': 1920, 'height': 1080},
                     'modes': [{'id': 'a', 'width': 1920, 'height': 1080}, {'id': 'b', 'width': 1280, 'height': 720}]}]
        snapshot = [[0, 0, 1.0, 0, True, [['DP-1', 'a', {}], ['HDMI-A-1', 'a', {}]]]]
        with mock.patch.object(displays, 'monitors', return_value=monitors), \
                mock.patch.object(displays, 'snapshot', return_value=snapshot):
            with self.assertRaises(ValueError):
                displays.with_modes({'DP-1': 'b'})


class DetectionTests(unittest.TestCase):
    def setUp(self):
        displays.reset_backend()

    def tearDown(self):
        displays.reset_backend()

    def test_kde_prefers_kscreen(self):
        env = {'XDG_CURRENT_DESKTOP': 'KDE', 'XDG_SESSION_TYPE': 'wayland',
               'WAYLAND_DISPLAY': 'wayland-0', 'DISPLAY': ':0'}

        def fake_run(argv, timeout=5):
            if argv == ['kscreen-doctor', '--json']:
                return 0, json.dumps(KSCREEN), ''
            raise AssertionError('unexpected command: %r' % (argv,))

        with mock.patch.dict(os.environ, env, clear=True), \
                mock.patch.object(displays, '_run', side_effect=fake_run), \
                mock.patch.object(displays, 'call', side_effect=AssertionError('Mutter must not be probed first')):
            self.assertEqual(displays.backend_name(), 'KScreen')
            self.assertFalse(displays.supports_custom_modes())

    def test_niri_uses_mutter(self):
        env = {'XDG_CURRENT_DESKTOP': 'niri', 'XDG_SESSION_TYPE': 'wayland',
               'WAYLAND_DISPLAY': 'wayland-1'}
        with mock.patch.dict(os.environ, env, clear=True), \
                mock.patch.object(displays, 'call', return_value=MUTTER_STATE), \
                mock.patch.object(displays, '_run', side_effect=AssertionError('no CLI probe expected')):
            self.assertEqual(displays.backend_name(), 'Mutter')
            self.assertTrue(displays.supports_custom_modes())

    def test_wlroots_uses_wlr_randr(self):
        env = {'XDG_CURRENT_DESKTOP': 'labwc', 'XDG_SESSION_TYPE': 'wayland',
               'WAYLAND_DISPLAY': 'wayland-1'}

        def fake_run(argv, timeout=5):
            if argv == ['kscreen-doctor', '--json']:
                return 0, 'kscreen.doctor: Invalid config.', ''
            if argv == ['wlr-randr', '--json']:
                return 0, json.dumps(WLR_JSON), ''
            raise AssertionError('unexpected command: %r' % (argv,))

        with mock.patch.dict(os.environ, env, clear=True), \
                mock.patch.object(displays, 'call', side_effect=displays.DisplayError('no Mutter')), \
                mock.patch.object(displays, '_run', side_effect=fake_run):
            self.assertEqual(displays.backend_name(), 'wlr-randr')
            self.assertFalse(displays.supports_custom_modes())

    def test_x11_wm_uses_xrandr(self):
        env = {'XDG_CURRENT_DESKTOP': 'i3', 'XDG_SESSION_TYPE': 'x11', 'DISPLAY': ':0'}

        def fake_run(argv, timeout=5):
            if argv == ['kscreen-doctor', '--json']:
                return 1, '', 'kscreen-doctor: cannot connect to KWin'
            if argv == ['xrandr', '--query']:
                return 0, XRANDR_TEXT, ''
            raise AssertionError('unexpected command: %r' % (argv,))

        with mock.patch.dict(os.environ, env, clear=True), \
                mock.patch.object(displays, 'call', side_effect=displays.DisplayError('no Mutter')), \
                mock.patch.object(displays, '_run', side_effect=fake_run):
            self.assertEqual(displays.backend_name(), 'X11 RandR')
            self.assertFalse(displays.supports_custom_modes())

    def test_no_backend_raises_display_error(self):
        env = {'XDG_CURRENT_DESKTOP': 'unknown', 'XDG_SESSION_TYPE': 'x11', 'DISPLAY': ':0'}
        with mock.patch.dict(os.environ, env, clear=True), \
                mock.patch.object(displays, 'call', side_effect=displays.DisplayError('no session bus')), \
                mock.patch.object(displays, '_run', side_effect=displays.DisplayError('missing tool')):
            with self.assertRaises(displays.DisplayError) as ctx:
                displays.monitors()
            self.assertIn('No supported display backend found', str(ctx.exception))
            self.assertIsNone(displays.backend_name())

    def test_backend_is_cached(self):
        env = {'XDG_CURRENT_DESKTOP': 'i3', 'XDG_SESSION_TYPE': 'x11', 'DISPLAY': ':0'}

        def fake_run(argv, timeout=5):
            if argv == ['kscreen-doctor', '--json']:
                return 1, '', 'no KWin'
            if argv == ['xrandr', '--query']:
                return 0, XRANDR_TEXT, ''
            raise AssertionError('unexpected command: %r' % (argv,))

        with mock.patch.dict(os.environ, env, clear=True), \
                mock.patch.object(displays, 'call', side_effect=displays.DisplayError('no Mutter')):
            with mock.patch.object(displays, '_run', side_effect=fake_run):
                self.assertEqual(displays.backend_name(), 'X11 RandR')
            with mock.patch.object(displays, '_run', side_effect=AssertionError('must stay cached')):
                self.assertEqual(displays.backend_name(), 'X11 RandR')


if __name__ == '__main__':
    unittest.main()
