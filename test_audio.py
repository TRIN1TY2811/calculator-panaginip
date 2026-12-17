import io
import subprocess
import unittest
from unittest.mock import Mock, patch

from calculator import Calculator


@patch("calculator.sys.platform", "linux")
@patch("calculator.shutil.which", side_effect=lambda name: f"/usr/bin/{name}")
@patch("calculator.subprocess.Popen")
class LinuxAudioTests(unittest.TestCase):
    def setUp(self):
        # Exercise the audio handlers without opening a Tk window.
        self.calc = Calculator.__new__(Calculator)
        self.calc.root = Mock()
        self.calc._audio_process = None

    def test_player_receives_mp3_as_one_argument(self, popen, which):
        which.side_effect = lambda name: "/usr/bin/ffplay" if name == "ffplay" else None
        self.calc._play_audio()
        command = popen.call_args.args[0]
        self.assertEqual(command[0], "/usr/bin/ffplay")
        self.assertEqual(command[-1], self.calc._get_audio_path())
        popen.return_value.wait.assert_not_called()

        popen.return_value.poll.return_value = 0
        self.calc.root.after.call_args.args[1]()
        self.assertIsNone(self.calc._audio_process)
        popen.assert_called_once()

    def test_failed_player_tries_next_player(self, popen, which):
        failed, working = Mock(), Mock()
        failed.poll.return_value = 1
        popen.side_effect = [failed, working]
        self.calc._play_audio()
        self.calc.root.after.call_args.args[1]()
        self.assertIs(self.calc._audio_process, working)
        self.assertEqual(popen.call_args.args[0][0], "/usr/bin/ffplay")

    def test_close_stops_player_and_cancels_fallback(self, popen, which):
        process = popen.return_value
        process.poll.return_value = None
        process.wait.side_effect = [subprocess.TimeoutExpired("mpg123", 0.25), 0]
        self.calc._play_audio()
        pending_check = self.calc.root.after.call_args.args[1]
        self.calc._on_close()
        process.terminate.assert_called_once()
        process.kill.assert_called_once()
        self.calc.root.destroy.assert_called_once()
        process.poll.return_value = -9
        pending_check()
        popen.assert_called_once()

    def test_missing_player_gives_install_hint(self, popen, which):
        which.side_effect = None
        which.return_value = None
        with patch("sys.stderr", new_callable=io.StringIO) as stderr:
            self.calc._play_audio()
        self.assertIn("Install mpg123", stderr.getvalue())
        popen.assert_not_called()
