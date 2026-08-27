#!/usr/bin/env python3
"""Inspect uncompressed PCM WAV files using only the Python standard library."""

from __future__ import annotations

import argparse
import json
import math
import sys
import wave
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable, Iterator


SUPPORTED_SAMPLE_WIDTHS = {1, 2, 3, 4}


@dataclass(frozen=True)
class AudioReport:
    path: str
    channels: int
    sample_rate_hz: int
    bit_depth: int
    frames: int
    duration_seconds: float
    sample_peak_dbfs: float | None
    rms_dbfs: float | None
    clipped_samples: int
    clipped_percent: float
    silent_samples: int
    silent_percent: float
    dc_offset: float


def dbfs(value: float) -> float | None:
    """Convert a normalized linear amplitude to dBFS."""
    if value <= 0:
        return None
    return 20.0 * math.log10(value)


def decode_pcm(data: bytes, sample_width: int) -> Iterator[int]:
    """Yield signed integer samples from little-endian PCM bytes."""
    if sample_width not in SUPPORTED_SAMPLE_WIDTHS:
        raise ValueError(f"Unsupported PCM sample width: {sample_width} bytes")

    for offset in range(0, len(data), sample_width):
        raw = data[offset : offset + sample_width]
        if len(raw) != sample_width:
            break
        if sample_width == 1:
            yield raw[0] - 128
        else:
            yield int.from_bytes(raw, byteorder="little", signed=True)


def analyse_wav(path: Path, silence_dbfs: float = -60.0) -> AudioReport:
    """Analyse levels and simple integrity indicators for a PCM WAV file."""
    with wave.open(str(path), "rb") as wav_file:
        if wav_file.getcomptype() != "NONE":
            raise ValueError(f"{path}: compressed WAV is not supported")

        channels = wav_file.getnchannels()
        sample_rate = wav_file.getframerate()
        sample_width = wav_file.getsampwidth()
        frames = wav_file.getnframes()

        if sample_width not in SUPPORTED_SAMPLE_WIDTHS:
            raise ValueError(f"{path}: unsupported {sample_width * 8}-bit PCM")

        full_scale = float(1 << (sample_width * 8 - 1))
        clipping_threshold = full_scale * 0.999
        silence_threshold = full_scale * (10.0 ** (silence_dbfs / 20.0))

        sample_count = 0
        max_abs = 0
        sum_samples = 0.0
        sum_squares = 0.0
        clipped = 0
        silent = 0

        while True:
            chunk = wav_file.readframes(65_536)
            if not chunk:
                break
            for sample in decode_pcm(chunk, sample_width):
                absolute = abs(sample)
                sample_count += 1
                max_abs = max(max_abs, absolute)
                sum_samples += sample
                sum_squares += sample * sample
                if absolute >= clipping_threshold:
                    clipped += 1
                if absolute <= silence_threshold:
                    silent += 1

    peak_linear = max_abs / full_scale if sample_count else 0.0
    rms_linear = math.sqrt(sum_squares / sample_count) / full_scale if sample_count else 0.0
    dc_offset = (sum_samples / sample_count) / full_scale if sample_count else 0.0
    duration = frames / sample_rate if sample_rate else 0.0

    return AudioReport(
        path=str(path),
        channels=channels,
        sample_rate_hz=sample_rate,
        bit_depth=sample_width * 8,
        frames=frames,
        duration_seconds=round(duration, 6),
        sample_peak_dbfs=_round_optional(dbfs(peak_linear)),
        rms_dbfs=_round_optional(dbfs(rms_linear)),
        clipped_samples=clipped,
        clipped_percent=round(100.0 * clipped / sample_count, 6) if sample_count else 0.0,
        silent_samples=silent,
        silent_percent=round(100.0 * silent / sample_count, 6) if sample_count else 0.0,
        dc_offset=round(dc_offset, 8),
    )


def _round_optional(value: float | None) -> float | None:
    return round(value, 3) if value is not None else None


def format_db(value: float | None) -> str:
    return "-inf" if value is None else f"{value:.3f}"


def format_report(report: AudioReport) -> str:
    return "\n".join(
        [
            f"File: {report.path}",
            f"Format: {report.channels} ch, {report.sample_rate_hz} Hz, {report.bit_depth}-bit PCM",
            f"Duration: {report.duration_seconds:.3f} s",
            f"Sample peak: {format_db(report.sample_peak_dbfs)} dBFS",
            f"RMS: {format_db(report.rms_dbfs)} dBFS",
            f"Potential clipping: {report.clipped_samples} samples ({report.clipped_percent:.6f}%)",
            f"Silence: {report.silent_samples} samples ({report.silent_percent:.6f}%)",
            f"DC offset: {report.dc_offset:.8f}",
        ]
    )


def parse_args(argv: Iterable[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="+", type=Path, help="PCM WAV files to inspect")
    parser.add_argument("--silence-dbfs", type=float, default=-60.0, help="Silence threshold (default: -60 dBFS)")
    parser.add_argument("--json", action="store_true", help="Print a JSON array")
    return parser.parse_args(argv)


def main(argv: Iterable[str] | None = None) -> int:
    args = parse_args(argv)
    reports: list[AudioReport] = []
    failed = False

    for path in args.files:
        try:
            reports.append(analyse_wav(path, args.silence_dbfs))
        except (OSError, ValueError, wave.Error) as exc:
            print(f"error: {exc}", file=sys.stderr)
            failed = True

    if args.json:
        print(json.dumps([asdict(report) for report in reports], indent=2))
    else:
        print("\n\n".join(format_report(report) for report in reports))

    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())

