# audio-workbench

Command-line tools for finished audio, behind one executable: `awb`.

| Command | What it does |
|---------|--------------|
| [`awb bpm-lock`](docs/bpm-lock.md) | Locks a track to one fixed tempo by time-stretching each beat interval onto a uniform grid, pitch unchanged. Removes drift, keeps the groove; can keep intentional tempo changes as sections and apply one time map to a set of stems. |
| [`awb beat-split`](docs/beat-split.md) | Splits tracks into chunks of a fixed number of beats via an inspectable beat map; applies one map to the stems of a mix and exports it as a MIDI tempo map. |
| [`awb stem-split`](docs/stem-split.md) | Splits a track into vocals, drums, bass, guitar, piano and other with neural separation models (Mel-Band RoFormer for vocals, Demucs for the rest). |
| [`awb drum-kit`](docs/drum-kit.md) | Extracts the drums, separates them per drum and writes the best one-shots of each. |

Each command stands on its own; none is a fixed step after another. They share
the parts where they meet: audio I/O, beat tracking and source separation live
in `audio_workbench.core`.

## Requirements

- Python ≥ 3.10. With the `separation` extra: Python 3.10–3.14 (3.12 is the
  tested version; PyTorch has no wheels for 3.15 yet).
- `ffmpeg` / `ffprobe` on PATH.
- Recommended for `bpm-lock`: the `rubberband` CLI (`brew install rubberband`).

## Install

```bash
# all commands
uv tool install --python 3.12 'audio-workbench[separation] @ git+https://github.com/mdbtq/audio-workbench'

# only bpm-lock and beat-split, without PyTorch and the separation models
uv tool install git+https://github.com/mdbtq/audio-workbench
```

From a local checkout: `make build/install`. Without the `separation` extra,
`stem-split` and `drum-kit` stop with a message that names it.

## Usage

```bash
awb --help                                # list the commands
awb bpm-lock track.wav --bpm 174
awb beat-split split track.wav -n 16
awb stem-split track.flac
awb drum-kit track.wav
awb <command> --help                      # the options of one command
```

`audio-workbench` is a long alias of `awb`. The former executables (`bpm-lock`,
`beat-split`, `stem-split`, `drum-kit`) are still installed as short forms of
`awb <command>`, so existing scripts keep working.

## Coming from the separate tools

This repository replaces [bpm-lock](https://github.com/mdbtq/bpm-lock),
[beat-split](https://github.com/mdbtq/beat-split),
[stem-split](https://github.com/mdbtq/stem-split) and
[drum-kit](https://github.com/mdbtq/drum-kit). Their full history is merged in,
and their release tags are kept with the tool as prefix (`bpm-lock-v1.2.2`).

- Uninstall the old tools first (`uv tool uninstall bpm-lock` and so on): they
  install executables with the same names.
- Options and output are unchanged. `--version` now prints the audio-workbench
  version.
- Beat maps (`*.beats.json`) written by beat-split 0.5 are read as before.
- Model weights cached by stem-split in `~/.cache/stem-split/audio-separator`
  are reused; new installs cache them in `~/.cache/audio-workbench/audio-separator`.
- Python imports moved: `bpm_lock` is now `audio_workbench.bpm_lock`, and the
  shared modules `audio_io`, `beats` and `separators` are in `audio_workbench.core`.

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

### Adding a command

1. Create `src/audio_workbench/<name>/` with a `cli.py` that defines
   `main(argv, prog)` and `command = Command("<name>", "<summary>", main)`.
2. Register it in `pyproject.toml` under
   `[project.entry-points."audio_workbench.commands"]`.
3. Put code that another command could use in `core`, not in the command.
4. Add `tests/test_<name>.py` and `docs/<name>.md`.

A separate package can register a command in the same entry-point group.

## Development

```bash
make build/venv     # .venv with all extras, editable
make test/all       # all tests, no model needed
make test/core      # the same without the separation extra
make test/model     # also run the real separation models (downloads the weights once)
```

## License

MIT — see [LICENSE](LICENSE).
