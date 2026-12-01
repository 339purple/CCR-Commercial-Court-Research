import unittest
from unittest.mock import patch

import launch


class LauncherTests(unittest.TestCase):
    @patch('launch.webbrowser.open', return_value=True)
    @patch('launch.subprocess.Popen')
    @patch('launch.available', return_value={'cases': 5})
    def test_running_app_opens_without_duplicate_process(self, available, popen, browser):
        launch.main()
        popen.assert_not_called()
        browser.assert_called_once_with(launch.URL)

    @patch('launch.time.sleep')
    @patch('launch.webbrowser.open', return_value=True)
    @patch('launch.subprocess.Popen')
    @patch('launch.available', side_effect=[None, None, {'cases': 5}])
    def test_starts_app_and_waits_before_opening(self, available, popen, browser, sleep):
        popen.return_value.poll.return_value = None
        launch.main()
        self.assertEqual(popen.call_args.args[0][1:], ['-u', str(launch.ROOT / 'start.py')])
        self.assertTrue(popen.call_args.kwargs['start_new_session'])
        sleep.assert_called_once_with(.5)
        browser.assert_called_once_with(launch.URL)

    @patch('launch.webbrowser.open')
    @patch('launch.subprocess.Popen')
    @patch('launch.available', return_value=None)
    def test_failed_start_does_not_open_browser(self, available, popen, browser):
        popen.return_value.poll.return_value = 1
        with self.assertRaisesRegex(SystemExit, 'failed to start'):
            launch.main()
        browser.assert_not_called()
