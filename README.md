# Audio Workbench

Purpose-built audio tools for practical workflows, unified under one executable: `awb`.

| Command | What it does |
|---------|--------------|
| [`awb bpm-lock`](docs/bpm-lock.md) | Puts a drifting track on one fixed tempo, so it lines up with a DAW grid. Pitch and groove stay; intentional tempo changes can stay as sections; a set of stems gets one identical stretch. |
| [`awb beat-split`](docs/beat-split.md) | Cuts tracks into bars, phrases or sections, and the stems of a mix at the same points. The beat map can be checked before cutting and exported as a MIDI tempo map. |
| [`awb stem-split`](docs/stem-split.md) | Splits a track into vocals, drums, bass, guitar, piano and other: one folder per track, ready for bpm-lock's stem mode. |
| [`awb drum-kit`](docs/drum-kit.md) | Pulls the drums out of a track and writes the best one-shots per drum: kick, snare, toms, hihat, ride, crash. |

Each command stands on its own; none is a fixed step after another.

## Typical workflows

```bash
# equal-length 4-bar loops from a track without a click
awb bpm-lock track.wav --bpm 174                  # -> track_locked.wav
awb beat-split split track_locked.wav -n 16       # -> track_locked_beats16/

# stems on one fixed tempo, for a remix
awb stem-split track.flac                         # -> track_stems/
awb bpm-lock track_stems/ --reference drums       # -> track_stems/*_locked.flac

# a drum kit from a reference track
awb drum-kit track.wav                            # -> track_drumkit/
```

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

## Development

Architecture, adding a command and running the tests: see
[docs/development.md](docs/development.md).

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

## License

MIT — see [LICENSE](LICENSE).
