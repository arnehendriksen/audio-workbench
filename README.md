# Audio Workbench

![Audio Workbench](.github/social-preview.jpg)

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
uv tool install --python 3.12 'audio-workbench[separation] @ git+https://github.com/arnehendriksen/audio-workbench'

# only bpm-lock and beat-split, without PyTorch and the separation models
uv tool install git+https://github.com/arnehendriksen/audio-workbench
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

`audio-workbench` is a long alias of `awb`. Each command is also installed as
an executable of its own (`bpm-lock`, `beat-split`, `stem-split`, `drum-kit`),
a short form of `awb <command>`.

## Development

Architecture, adding a command and running the tests: see
[docs/development.md](docs/development.md).

## License

MIT — see [LICENSE](LICENSE).
