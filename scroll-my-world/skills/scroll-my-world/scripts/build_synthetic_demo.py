#!/usr/bin/env python3
"""Build a no-credits demo whose adjacent clips share exact anchor frames."""

from __future__ import annotations

import argparse
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile


ANCHORS = [
    {"bg": (238, 232, 219), "accent": (225, 92, 61), "x": 0.18, "y": 0.52, "scale": 0.80},
    {"bg": (229, 218, 197), "accent": (220, 126, 58), "x": 0.33, "y": 0.48, "scale": 0.92},
    {"bg": (207, 225, 212), "accent": (57, 130, 106), "x": 0.48, "y": 0.45, "scale": 1.02},
    {"bg": (199, 217, 229), "accent": (54, 106, 146), "x": 0.61, "y": 0.48, "scale": 0.94},
    {"bg": (220, 205, 229), "accent": (118, 76, 153), "x": 0.72, "y": 0.44, "scale": 1.04},
    {"bg": (239, 215, 218), "accent": (181, 65, 91), "x": 0.52, "y": 0.40, "scale": 1.20},
]

SEGMENTS = [
    ("origin", 0, 1),
    ("connector-1", 1, 2),
    ("craft", 2, 3),
    ("connector-2", 3, 4),
    ("finale", 4, 5),
]


def interpolate(start, end, amount):
    return start + (end - start) * amount


def interpolate_color(start, end, amount):
    return tuple(round(interpolate(a, b, amount)) for a, b in zip(start, end))


def fill_rect(buffer, width, height, x0, y0, x1, y1, color):
    x0, x1 = max(0, x0), min(width, x1)
    y0, y1 = max(0, y0), min(height, y1)
    row = bytes(color) * max(0, x1 - x0)
    for y in range(y0, y1):
        start = (y * width + x0) * 3
        buffer[start : start + len(row)] = row


def fill_ellipse(buffer, width, height, cx, cy, rx, ry, color):
    if rx <= 0 or ry <= 0:
        return
    for y in range(max(0, cy - ry), min(height, cy + ry + 1)):
        normalized = (y - cy) / ry
        span = round(rx * max(0.0, 1.0 - normalized * normalized) ** 0.5)
        fill_rect(buffer, width, height, cx - span, y, cx + span + 1, y + 1, color)


def render_frame(width, height, start, end, amount):
    bg = interpolate_color(start["bg"], end["bg"], amount)
    accent = interpolate_color(start["accent"], end["accent"], amount)
    data = bytearray(bytes(bg) * width * height)

    horizon = round(height * (0.68 if width >= height else 0.64))
    fill_rect(data, width, height, 0, horizon, width, height, darken(bg, 12))
    for x in range(0, width, max(16, width // 16)):
        fill_rect(data, width, height, x, horizon, x + 1, height, darken(bg, 22))
    for y in range(horizon, height, max(14, height // 12)):
        fill_rect(data, width, height, 0, y, width, y + 1, darken(bg, 22))

    x = round(interpolate(start["x"], end["x"], amount) * width)
    y = round(interpolate(start["y"], end["y"], amount) * height)
    scale = interpolate(start["scale"], end["scale"], amount)
    unit = round(min(width, height) * 0.22 * scale)

    fill_ellipse(data, width, height, x, y + unit // 2, unit, max(4, unit // 4), darken(bg, 42))
    fill_rect(data, width, height, x - unit, y - unit // 2, x + unit, y + unit // 2, accent)
    fill_rect(data, width, height, x - unit + 8, y - unit // 2 + 8, x + unit - 8, y - 2, lighten(accent, 28))
    fill_rect(data, width, height, x - unit // 2, y - unit, x + unit // 2, y - unit // 2, darken(accent, 18))
    fill_rect(data, width, height, x - unit // 3, y - unit + 8, x + unit // 3, y - unit // 2, lighten(accent, 18))

    sun_x = round(width * interpolate(0.82, 0.18, amount))
    sun_y = round(height * 0.18)
    fill_ellipse(data, width, height, sun_x, sun_y, max(8, unit // 4), max(8, unit // 4), lighten(accent, 45))
    return bytes(data)


def lighten(color, amount):
    return tuple(min(255, value + amount) for value in color)


def darken(color, amount):
    return tuple(max(0, value - amount) for value in color)


def encode_chain(output, suffix, width, height, fps, duration, ffmpeg):
    frame_count = max(2, round(fps * duration))
    created = []
    with tempfile.TemporaryDirectory(prefix="scroll-my-world-demo-") as temp_dir:
        temp = pathlib.Path(temp_dir)
        for name, start_index, end_index in SEGMENTS:
            frame_dir = temp / name
            frame_dir.mkdir()
            for frame_index in range(frame_count):
                amount = frame_index / (frame_count - 1)
                pixels = render_frame(width, height, ANCHORS[start_index], ANCHORS[end_index], amount)
                frame_path = frame_dir / f"frame-{frame_index:04d}.ppm"
                with frame_path.open("wb") as handle:
                    handle.write(f"P6\n{width} {height}\n255\n".encode("ascii"))
                    handle.write(pixels)

            destination = output / f"{name}{suffix}.mp4"
            subprocess.run(
                [
                    ffmpeg,
                    "-v",
                    "error",
                    "-y",
                    "-framerate",
                    str(fps),
                    "-i",
                    str(frame_dir / "frame-%04d.ppm"),
                    "-an",
                    "-c:v",
                    "libx264",
                    "-preset",
                    "slow",
                    "-crf",
                    "0",
                    "-pix_fmt",
                    "yuv420p",
                    "-g",
                    str(max(2, fps // 2)),
                    "-keyint_min",
                    str(max(2, fps // 2)),
                    "-sc_threshold",
                    "0",
                    "-movflags",
                    "+faststart",
                    str(destination),
                ],
                check=True,
            )
            created.append(destination)

            if name in {"origin", "craft", "finale"}:
                poster = output / f"{name}{suffix}.png"
                subprocess.run(
                    [
                        ffmpeg,
                        "-v",
                        "error",
                        "-y",
                        "-i",
                        str(destination),
                        "-frames:v",
                        "1",
                        str(poster),
                    ],
                    check=True,
                )
                created.append(poster)
    return created


def write_manifest(output):
    seams = []
    names = [name for name, _, _ in SEGMENTS]
    for suffix in ("", "-mobile"):
        for left, right in zip(names, names[1:]):
            seams.append({"left": f"{left}{suffix}.mp4", "right": f"{right}{suffix}.mp4"})
    manifest = {"description": "Synthetic frame-locked desktop and portrait chains", "seams": seams}
    path = output / "seams.json"
    path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return path


def parse_args(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    default_output = pathlib.Path(__file__).resolve().parents[1] / "assets/demo/generated"
    parser.add_argument("--output", type=pathlib.Path, default=default_output)
    parser.add_argument("--fps", type=int, default=24)
    parser.add_argument("--duration", type=float, default=1.5)
    parser.add_argument("--ffmpeg", default="ffmpeg")
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv or sys.argv[1:])
    if not shutil.which(args.ffmpeg):
        print("error: ffmpeg is required", file=sys.stderr)
        return 2
    if args.fps < 1 or args.duration <= 0:
        print("error: fps and duration must be positive", file=sys.stderr)
        return 2

    output = args.output.expanduser().resolve()
    output.mkdir(parents=True, exist_ok=True)
    encode_chain(output, "", 480, 270, args.fps, args.duration, args.ffmpeg)
    encode_chain(output, "-mobile", 270, 480, args.fps, args.duration, args.ffmpeg)
    manifest = write_manifest(output)
    print(f"Synthetic demo assets: {output}")
    print(f"Seam manifest: {manifest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
