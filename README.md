# Audio Engineering Toolkit

A small, practical portfolio project for repeatable audio quality-control, conversion and voice-dataset preparation workflows.

The scripts are intentionally transparent and non-destructive: input files are never overwritten, FFmpeg commands are visible, and outputs are written to a separate directory. The accompanying sound-design notes document creative workflows with DAWs, synthesizers and plugin effects.

## What this repository demonstrates

- Critical-listening concepts translated into measurable checks
- Safe batch processing and repeatable delivery conventions
- Voice-source preparation for cloning and generation workflows
- Clear technical documentation for creative and non-technical users
- Sound-design methods that remain useful across different DAWs and plugins

## Tools

| Tool | Purpose |
| --- | --- |
| `audio_qc.py` | Inspect PCM WAV files for level, RMS, clipping, silence and DC offset |
| `batch_convert.py` | Convert folders of audio with FFmpeg without touching the originals |
| `voice_dataset_prep.py` | Prepare clean, consistently formatted speech files and a manifest |

## Requirements

- Python 3.10 or newer
- FFmpeg for conversion and voice preparation

The WAV quality analyser uses only the Python standard library.

Check your installation:

```bash
python3 --version
ffmpeg -version
```

## Quick start

Clone the repository and enter it:

```bash
git clone https://github.com/andreataruggi-png/audio-engineering-toolkit.git
cd audio-engineering-toolkit
```

Analyse one or more PCM WAV files:

```bash
python3 audio_qc.py input.wav
python3 audio_qc.py recordings/*.wav --json
```

Batch-convert a folder to 48 kHz, 24-bit WAV:

```bash
python3 batch_convert.py recordings converted --format wav --sample-rate 48000 --bit-depth 24
```

Prepare voice recordings as mono 48 kHz, 24-bit WAV, trimming edge silence:

```bash
python3 voice_dataset_prep.py raw_voice prepared_voice
```

Preview every FFmpeg operation without creating files:

```bash
python3 voice_dataset_prep.py raw_voice prepared_voice --dry-run
```

Optional loudness normalization is explicit rather than automatic:

```bash
python3 voice_dataset_prep.py raw_voice prepared_voice --normalize --target-lufs -23
```

## Quality-control metrics

`audio_qc.py` reports:

- Format, channels, sample rate, bit depth and duration
- Sample peak and RMS in dBFS
- Potentially clipped sample count and percentage
- Samples below a configurable silence threshold
- DC offset as a normalized full-scale value

These measurements support listening; they do not replace it. Perceived distortion, room tone, formant damage, phase issues and voice naturalness still require trained ears.

## Voice preparation philosophy

Voice cloning and generation depend on consistent, natural source recordings. The default workflow therefore:

1. preserves the original files;
2. converts to mono, uncompressed PCM WAV;
3. applies conservative edge-silence trimming;
4. avoids automatic denoising or dynamics processing;
5. creates a CSV manifest for traceability.

Normalization is optional because excessive processing can reduce natural dynamics or introduce artifacts.

## Sound-design notes

- [Synthesis recipes](docs/sound-design/synthesis-recipes.md)
- [Plugin FX chains](docs/sound-design/fx-chain-recipes.md)
- [DAW workflows](docs/sound-design/daw-workflows.md)
- [Patch documentation template](docs/sound-design/patch-sheet-template.md)

These recipes are synth-agnostic. They can be implemented with Ableton Live instruments or comparable VST synthesizers and adapted to hardware instruments.

## Tests

Run the standard-library test suite:

```bash
python3 -m unittest discover -s tests -v
```

## Scope

This is a compact reference implementation and portfolio project, not a replacement for audited broadcast metering, restoration software or secure production infrastructure. Validate settings against each client's delivery specification.

## Author

Andrea Taruggi - Audio Engineer, Voice Design and Sound Design



