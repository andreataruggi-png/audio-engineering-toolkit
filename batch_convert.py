#!/usr/bin/env python3
"""Batch-convert audio with FFmpeg while preserving source files."""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Iterable


SUPPORTED_INPUTS = {".wav", ".aif", ".aiff", ".flac", ".mp3", ".m4a", ".ogg"}
CODECS = {
    ("wav", 16): ["-c:a", "pcm_s16le"],
    ("wav", 24): ["-c:a", "pcm_s24le"],
    ("wav", 32): ["-c:a", "pcm_s32le"],
    ("flac", 16): ["-c:a", "flac", "-sample_fmt", "s16"],
    ("flac", 24): ["-c:a", "flac", "-sample_fmt", "s32", "-bits_per_raw_sample", "24"],
}


def discover_audio(source: Path, recursive: bool) -> list[Path]:
    iterator = source.rglob("*") if recursive else source.glob("*")
    return sorted(path for path in iterator if path.is_file() and path.suffix.lower() in SUPPORTED_INPUTS)


def build_command(
    ffmpeg: str,
    source: Path,
    destination: Path,
    output_format: str,
    sample_rate: int,
    bit_depth: int,
    channels: int | None,
    overwrite: bool,
) -> list[str]:
    codec = ["-c:a", "libmp3lame", "-b:a", "320k"] if output_format == "mp3" else CODECS.get((output_format, bit_depth))
    if codec is None:
        raise ValueError(f"Unsupported format/bit-depth combination: {output_format}/{bit_depth}")

    command = [ffmpeg, "-hide_banner", "-loglevel", "error", "-y" if overwrite else "-n", "-i", str(source)]
    command.extend(["-map_metadata", "0", "-ar", str(sample_rate)])
    if channels is not None:
        command.extend(["-ac", str(channels)])
    command.extend(codec)
    command.append(str(destination))
    return command


def parse_args(argv: Iterable[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Folder containing source audio")
    parser.add_argument("destination", type=Path, help="Separate output folder")
    parser.add_argument("--format", choices=("wav", "flac", "mp3"), default="wav")
    parser.add_argument("--sample-rate", type=int, default=48_000)
    parser.add_argument("--bit-depth", type=int, choices=(16, 24, 32), default=24)
    parser.add_argument("--channels", type=int, choices=(1, 2), help="Force mono or stereo")
    parser.add_argument("--recursive", action="store_true")
    parser.add_argument("--overwrite", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    return parser.parse_args(argv)


def main(argv: Iterable[str] | None = None) -> int:
    args = parse_args(argv)
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        print("error: FFmpeg was not found in PATH", file=sys.stderr)
        return 2
    if not args.source.is_dir():
        print(f"error: source folder does not exist: {args.source}", file=sys.stderr)
        return 2
    source_root = args.source.resolve()
    destination_root = args.destination.resolve()
    if destination_root == source_root or destination_root.is_relative_to(source_root):
        print("error: destination must be separate from, not inside, the source folder", file=sys.stderr)
        return 2

    files = discover_audio(args.source, args.recursive)
    if not files:
        print("No supported audio files found.")
        return 0

    failures = 0
    for source in files:
        relative = source.relative_to(args.source)
        destination = (args.destination / relative).with_suffix("." + args.format)
        destination.parent.mkdir(parents=True, exist_ok=True)
        try:
            command = build_command(
                ffmpeg, source, destination, args.format, args.sample_rate,
                args.bit_depth, args.channels, args.overwrite,
            )
        except ValueError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2

        print(" ".join(command))
        if not args.dry_run:
            result = subprocess.run(command, check=False)
            if result.returncode:
                failures += 1

    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
