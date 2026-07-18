#!/usr/bin/env python3
"""Validate decoded video boundaries with ffmpeg SSIM.

Each pair compares the final decoded frame of the left clip with the first
decoded frame of the right clip. Exit 0 means every seam met the threshold;
exit 1 means at least one seam differed; exit 2 means validation could not run.
"""

from __future__ import annotations

import argparse
import json
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
from typing import Any


SSIM_PATTERN = re.compile(r"All:(?P<value>(?:\d+(?:\.\d+)?)|inf)")


def parse_fraction(value: str) -> float:
    if "/" not in value:
        return float(value)
    numerator, denominator = value.split("/", 1)
    denominator_value = float(denominator)
    if denominator_value == 0:
        raise ValueError(f"Invalid fraction: {value}")
    return float(numerator) / denominator_value


def parse_ssim(log: str) -> float:
    matches = list(SSIM_PATTERN.finditer(log))
    if not matches:
        raise ValueError("ffmpeg did not emit an SSIM summary")
    value = matches[-1].group("value")
    return 1.0 if value == "inf" else float(value)


def build_report(seams: list[dict[str, Any]], threshold: float) -> dict[str, Any]:
    measured = [dict(seam, passed=seam["ssim"] >= threshold) for seam in seams]
    return {
        "threshold": threshold,
        "passed": all(seam["passed"] for seam in measured),
        "seams": measured,
    }


def run(command: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(command, check=True, capture_output=True, text=True)


def probe_video(path: pathlib.Path, ffprobe: str) -> dict[str, Any]:
    result = run(
        [
            ffprobe,
            "-v",
            "error",
            "-count_frames",
            "-select_streams",
            "v:0",
            "-show_entries",
            "stream=nb_read_frames,width,height,avg_frame_rate",
            "-of",
            "json",
            str(path),
        ]
    )
    streams = json.loads(result.stdout).get("streams", [])
    if not streams:
        raise ValueError(f"No video stream found in {path}")
    stream = streams[0]
    frame_count = int(stream.get("nb_read_frames") or 0)
    if frame_count < 1:
        raise ValueError(f"No decoded frames found in {path}")
    return {
        "frames": frame_count,
        "width": int(stream["width"]),
        "height": int(stream["height"]),
        "fps": parse_fraction(stream["avg_frame_rate"]),
    }


def extract_frame(source: pathlib.Path, frame_index: int, output: pathlib.Path, ffmpeg: str) -> None:
    run(
        [
            ffmpeg,
            "-v",
            "error",
            "-i",
            str(source),
            "-vf",
            f"select=eq(n\\,{frame_index})",
            "-fps_mode",
            "vfr",
            "-frames:v",
            "1",
            "-y",
            str(output),
        ]
    )
    if not output.exists():
        raise ValueError(f"Could not extract frame {frame_index} from {source}")


def compare_pair(left: pathlib.Path, right: pathlib.Path, ffmpeg: str, ffprobe: str) -> dict[str, Any]:
    left_info = probe_video(left, ffprobe)
    right_info = probe_video(right, ffprobe)
    left_size = (left_info["width"], left_info["height"])
    right_size = (right_info["width"], right_info["height"])
    if left_size != right_size:
        raise ValueError(f"Frame sizes differ at seam: {left_size} != {right_size}")

    with tempfile.TemporaryDirectory(prefix="scroll-my-world-seam-") as temp_dir:
        temp = pathlib.Path(temp_dir)
        left_frame = temp / "left.png"
        right_frame = temp / "right.png"
        extract_frame(left, left_info["frames"] - 1, left_frame, ffmpeg)
        extract_frame(right, 0, right_frame, ffmpeg)
        result = subprocess.run(
            [
                ffmpeg,
                "-v",
                "info",
                "-i",
                str(left_frame),
                "-i",
                str(right_frame),
                "-lavfi",
                "ssim",
                "-f",
                "null",
                "-",
            ],
            check=True,
            capture_output=True,
            text=True,
        )

    return {
        "left": str(left),
        "right": str(right),
        "ssim": parse_ssim(result.stderr),
        "leftFrame": left_info["frames"] - 1,
        "rightFrame": 0,
        "width": left_info["width"],
        "height": left_info["height"],
    }


def load_manifest(path: pathlib.Path) -> list[tuple[pathlib.Path, pathlib.Path]]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    base = path.parent
    pairs = []
    for seam in payload.get("seams", []):
        pairs.append((resolve_from(base, seam["left"]), resolve_from(base, seam["right"])))
    if not pairs:
        raise ValueError("Manifest must contain at least one seam pair")
    return pairs


def resolve_from(base: pathlib.Path, value: str) -> pathlib.Path:
    path = pathlib.Path(value).expanduser()
    return path if path.is_absolute() else (base / path).resolve()


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pair", action="append", nargs=2, metavar=("LEFT", "RIGHT"), default=[])
    parser.add_argument("--manifest", type=pathlib.Path)
    parser.add_argument("--threshold", type=float, default=0.985)
    parser.add_argument("--report", type=pathlib.Path)
    parser.add_argument("--ffmpeg", default="ffmpeg")
    parser.add_argument("--ffprobe", default="ffprobe")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv or sys.argv[1:])
    if not 0 <= args.threshold <= 1:
        print("error: --threshold must be between 0 and 1", file=sys.stderr)
        return 2
    if not shutil.which(args.ffmpeg) or not shutil.which(args.ffprobe):
        print("error: ffmpeg and ffprobe are required", file=sys.stderr)
        return 2

    pairs = [(pathlib.Path(left).resolve(), pathlib.Path(right).resolve()) for left, right in args.pair]
    try:
        if args.manifest:
            pairs.extend(load_manifest(args.manifest.resolve()))
        if not pairs:
            raise ValueError("Provide --pair LEFT RIGHT or --manifest FILE")
        for left, right in pairs:
            if not left.is_file() or not right.is_file():
                raise ValueError(f"Missing seam input: {left} or {right}")

        report = build_report(
            [compare_pair(left, right, args.ffmpeg, args.ffprobe) for left, right in pairs],
            args.threshold,
        )
    except (ValueError, OSError, subprocess.CalledProcessError, json.JSONDecodeError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2

    rendered = json.dumps(report, indent=2)
    print(rendered)
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(rendered + "\n", encoding="utf-8")
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
