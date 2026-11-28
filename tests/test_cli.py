"""The awb dispatcher and the command registry."""
import io
import unittest
from contextlib import redirect_stderr, redirect_stdout
from importlib.metadata import EntryPoint

from audio_workbench import __version__
from audio_workbench.cli import main
from audio_workbench.command import Command, CommandError, Registry

calls = []
echo = Command("echo", "record the arguments", lambda argv, prog: calls.append((argv, prog)) or 0)
misnamed = Command("other", "registered under another name", lambda argv, prog: 0)


def _registry(**targets: str) -> Registry:
    group = "audio_workbench.commands"
    return Registry({name: EntryPoint(name, target, group) for name, target in targets.items()})


def _run(argv, registry):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = main(argv, registry)
    return code, out.getvalue(), err.getvalue()


class InstalledCommands(unittest.TestCase):
    def test_all_four_tools_are_registered(self):
        registry = Registry()
        self.assertEqual(registry.names(), ["beat-split", "bpm-lock", "drum-kit", "stem-split"])
        for name in registry.names():
            self.assertEqual(registry.load(name).name, name)

    def test_command_help_uses_the_awb_prog(self):
        out = io.StringIO()
        with self.assertRaises(SystemExit) as exit_, redirect_stdout(out):
            main(["bpm-lock", "--help"])
        self.assertEqual(exit_.exception.code, 0)
        self.assertIn("usage: awb bpm-lock", out.getvalue())


class Dispatch(unittest.TestCase):
    def setUp(self):
        calls.clear()
        self.registry = _registry(echo=f"{__name__}:echo", other=f"{__name__}:echo",
                                  broken="no_such_module:command")

    def test_passes_the_remaining_arguments_and_prog(self):
        code, _, _ = _run(["echo", "a.wav", "--bpm", "150"], self.registry)
        self.assertEqual(code, 0)
        self.assertEqual(calls, [(["a.wav", "--bpm", "150"], "awb echo")])

    def test_unknown_command_suggests_a_close_one(self):
        code, _, err = _run(["ecko"], self.registry)
        self.assertEqual(code, 2)
        self.assertIn("did you mean 'echo'", err)

    def test_help_lists_commands_and_survives_a_broken_one(self):
        code, out, _ = _run(["--help"], self.registry)
        self.assertEqual(code, 0)
        self.assertIn("echo", out)
        self.assertIn("record the arguments", out)
        self.assertIn("broken", out)
        self.assertIn("unavailable", out)

    def test_no_arguments_prints_usage_and_fails(self):
        code, out, err = _run([], self.registry)
        self.assertEqual(code, 2)
        self.assertEqual(out, "")
        self.assertIn("usage:", err)

    def test_version(self):
        code, out, _ = _run(["--version"], self.registry)
        self.assertEqual(code, 0)
        self.assertIn(__version__, out)

    def test_entry_point_must_name_its_own_command(self):
        with self.assertRaises(CommandError):
            _registry(echo=f"{__name__}:misnamed").load("echo")


if __name__ == "__main__":
    unittest.main()
