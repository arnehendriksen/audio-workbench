# Development

```bash
make build/venv     # .venv with all extras, editable
make test/all       # all tests, no model needed
make test/core      # the same without the separation extra
make test/model     # also run the real separation models (downloads the weights once)
```

## Architecture

```
awb ─► cli.main ─► command.Registry ─► entry points "audio_workbench.commands"
                                         ├─ bpm_lock.cli.command
                                         ├─ beat_split.cli.command
                                         ├─ stem_split.cli.command
                                         └─ drum_kit.cli.command
                                                 │
                                                 ▼
                                    core: audio_io · beats · separators
```

Every command is a `Command(name, summary, run)` registered as an entry point.
The dispatcher knows no concrete command and imports only the one it runs, so
a command whose extra is missing does not affect the others. Each command
parses its own options.

The commands share the parts where they meet: audio I/O, beat tracking and
source separation live in `audio_workbench.core`.

## Adding a command

1. Create `src/audio_workbench/<name>/` with a `cli.py` that defines
   `main(argv, prog)` and `command = Command("<name>", "<summary>", main)`.
2. Register it in `pyproject.toml` under
   `[project.entry-points."audio_workbench.commands"]`.
3. Put code that another command could use in `core`, not in the command.
4. Add `tests/test_<name>.py` and `docs/<name>.md`.

A separate package can register a command in the same entry-point group.
