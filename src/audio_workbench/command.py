"""The interface every subcommand implements, and the registry that finds them.

A command is registered as an entry point in the ``audio_workbench.commands``
group, so the dispatcher knows no concrete command and a separate package can
add one without changing this one.
"""
from __future__ import annotations

from dataclasses import dataclass
from importlib.metadata import EntryPoint, entry_points
from typing import Callable

ENTRY_POINT_GROUP = "audio_workbench.commands"


@dataclass(frozen=True)
class Command:
    name: str
    summary: str
    run: Callable[[list[str] | None, str], int]  # (argv, prog) -> exit code


class CommandError(RuntimeError):
    pass


class Registry:
    """Commands by name. A command's module is imported only when it is loaded."""

    def __init__(self, points: dict[str, EntryPoint] | None = None):
        if points is None:
            points = {ep.name: ep for ep in entry_points(group=ENTRY_POINT_GROUP)}
        self._points = dict(sorted(points.items()))

    def names(self) -> list[str]:
        return list(self._points)

    def load(self, name: str) -> Command:
        try:
            command = self._points[name].load()
        except KeyError:
            raise CommandError(f"unknown command '{name}'") from None
        if not isinstance(command, Command) or command.name != name:
            raise CommandError(f"entry point '{name}' does not refer to a Command named '{name}'")
        return command
