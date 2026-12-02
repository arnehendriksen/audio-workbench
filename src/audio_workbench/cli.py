"""The executable: awb <command> [options]; each command parses its own options."""
from __future__ import annotations

import difflib
import os
import sys

from . import __version__
from .command import CommandError, Registry


def _prog() -> str:
    name = os.path.basename(sys.argv[0]) if sys.argv and sys.argv[0] else ""
    return name if name in ("awb", "audio-workbench") else "awb"


def _usage(prog: str, registry: Registry) -> str:
    lines = [f"usage: {prog} [--version] [-h] <command> [options]", "",
             "Purpose-built audio tools for practical workflows.", "", "commands:"]
    commands = []
    for name in registry.names():
        try:
            commands.append((name, registry.load(name).summary))
        except Exception as e:  # one broken command must not hide the others
            commands.append((name, f"(unavailable: {e})"))
    width = max((len(n) for n, _ in commands), default=0)
    lines += [f"  {name:<{width}}  {summary}" for name, summary in commands]
    lines += ["", f"Run '{prog} <command> --help' for the options of a command."]
    return "\n".join(lines)


def main(argv: list[str] | None = None, registry: Registry | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    registry = registry or Registry()
    prog = _prog()
    if not argv:
        print(_usage(prog, registry), file=sys.stderr)
        return 2
    first, rest = argv[0], argv[1:]
    if first in ("-h", "--help", "help"):
        print(_usage(prog, registry))
        return 0
    if first == "--version":
        print(f"{prog} {__version__}")
        return 0
    try:
        command = registry.load(first)
    except CommandError as e:
        hint = difflib.get_close_matches(first, registry.names(), n=1)
        print(f"{prog}: {e}" + (f"; did you mean '{hint[0]}'?" if hint else ""), file=sys.stderr)
        print(f"Run '{prog} --help' for the list of commands.", file=sys.stderr)
        return 2
    return command.run(rest, f"{prog} {first}")
