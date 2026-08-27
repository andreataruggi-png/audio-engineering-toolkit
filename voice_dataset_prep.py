#!/usr/bin/env python3
"""Prepare voice recordings for evaluation, cloning or generation workflows."""

from __future__ import annotations

import argparse
import csv
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Iterable


SUPPORTED_INPUTS = {".wav", ".aif", ".aiff", ".flac", ".mp3", ".m4a", ".ogg"}


def discover_audio(source: Path) -> list[Path]:
    return sorted(path for path in source.rglob("*") if path.is_file() and path.suffix.lower() in SUPPORTED_INPUTS)


def build_filter(
    trim_threshold_db: float,
    normalize: bool,
    target_lufs: float,
    edge_padding_ms: int = 20,
) -> str:
    filters = [
        "silenceremove="
        f"start_periods=1:start_threshold={trim_threshold_db}dB",
        "areverse",
        "silenceremove="
        f"start_periods=1:start_threshold={trim_threshold_db}dB",
        "areverse",
    ]
    if edge_padding_ms > 0:
        filters.extend([
            f"adelay={edge_padding_ms}ms:all=1",
            f"apad=pad_dur={edge_padding_ms / 1000.0:.3f}",
        ])
    if normalize:
        filters.append(f"loudnorm=I={target_lufs}:TP=-3:LRA=7")
    return ",".join(filters)


def build_command(
    ffmpeg: str,
    source: Path,
    destination: Path,
    sample_rate: int,
    trim_threshold_db: float,
    normalize: bool,
    target_lufs: float,
    edge_padding_ms: int,
    overwrite: bool,
) -> list[str]:
    return [
        ffmpeg,
        "-hide_banner",
        "-loglevel",
        "error",
        "-y" if overwrite else "-n",
        "-i",
        str(source),
        "-vn",
        "-ac",
        "1",
        "-ar",
        str(sample_rate),
        "-af",
        build_filter(trim_threshold_db, normalize, target_lufs, edge_padding_ms),
        "-c:a",
        "pcm_s24le",
        str(destination),
    ]


def safe_stem(relative: Path) -> str:
    parts = list(relative.with_suffix("").parts)
    return "__".join(part.replace(" ", "_") for part in parts)


def parse_args(argv: Iterable[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Folder containing raw voice recordings")
    parser.add_argument("destination", type=Path, help="Separate prepared-output folder")
    parser.add_argument("--sample-rate", type=int, default=48_000)
    parser.add_argument("--trim-threshold-db", type=float, default=-50.0)
    parser.add_argument("--edge-padding-ms", type=int, default=20, help="Silence retained at both boundaries")
    parser.add_argument("--normalize", action="store_true", help="Enable EBU R128 loudness normalization")
    parser.add_argument("--target-lufs", type=float, default=-23.0)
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

    files = discover_audio(args.source)
    if not files:
        print("No supported voice files found.")
        return 0

    args.destination.mkdir(parents=True, exist_ok=True)
    manifest_rows: list[dict[str, str]] = []
    failures = 0

    for index, source in enumerate(files, start=1):
        relative = source.relative_to(args.source)
        output_name = f"{index:04d}_{safe_stem(relative)}.wav"
        destination = args.destination / output_name
        command = build_command(
            ffmpeg, source, destination, args.sample_rate,
            args.trim_threshold_db, args.normalize, args.target_lufs,
            args.edge_padding_ms, args.overwrite,
        )
        print(" ".join(command))
        status = "dry-run"
        if not args.dry_run:
            result = subprocess.run(command, check=False)
            status = "ok" if result.returncode == 0 else "failed"
            if result.returncode:
                failures += 1
        manifest_rows.append({"source": str(relative), "output": output_name, "status": status})

    if not args.dry_run:
        manifest = args.destination / "manifest.csv"
        with manifest.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=("source", "output", "status"))
            writer.writeheader()
            writer.writerows(manifest_rows)
        print(f"Manifest: {manifest}")

    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
