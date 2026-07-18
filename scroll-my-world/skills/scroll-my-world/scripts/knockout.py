#!/usr/bin/env python3
"""Remove a flat, border-connected background from generated scene stills."""

from __future__ import annotations

import argparse
from collections import deque
from pathlib import Path

from PIL import Image, ImageFilter


def corner_color(image: Image.Image) -> tuple[int, int, int]:
    """Estimate the background from four pixels just inside the image corners."""
    width, height = image.size
    inset_x = min(1, width - 1)
    inset_y = min(1, height - 1)
    points = (
        (inset_x, inset_y),
        (max(0, width - 1 - inset_x), inset_y),
        (inset_x, max(0, height - 1 - inset_y)),
        (max(0, width - 1 - inset_x), max(0, height - 1 - inset_y)),
    )
    colors = [image.getpixel(point) for point in points]
    return tuple(sum(color[channel] for color in colors) // len(colors) for channel in range(3))


def knockout(
    source: Path,
    destination: Path,
    *,
    tolerance: float = 34.0,
    blur: float = 1.4,
) -> None:
    """Make only background-colored pixels reachable from an edge transparent."""
    image = Image.open(source).convert("RGB")
    width, height = image.size
    pixels = image.load()
    background = corner_color(image)
    tolerance_squared = tolerance * tolerance

    def is_background(x: int, y: int) -> bool:
        color = pixels[x, y]
        return sum((color[channel] - background[channel]) ** 2 for channel in range(3)) <= tolerance_squared

    connected = bytearray(width * height)
    queued = bytearray(width * height)
    frontier: deque[tuple[int, int]] = deque()

    def enqueue(x: int, y: int) -> None:
        index = y * width + x
        if not queued[index] and is_background(x, y):
            queued[index] = 1
            connected[index] = 1
            frontier.append((x, y))

    for x in range(width):
        enqueue(x, 0)
        enqueue(x, height - 1)
    for y in range(height):
        enqueue(0, y)
        enqueue(width - 1, y)

    while frontier:
        x, y = frontier.popleft()
        for next_x, next_y in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= next_x < width and 0 <= next_y < height:
                enqueue(next_x, next_y)

    alpha = Image.new("L", image.size, 255)
    alpha_pixels = alpha.load()
    for y in range(height):
        row = y * width
        for x in range(width):
            if connected[row + x]:
                alpha_pixels[x, y] = 0

    if blur > 0:
        alpha = alpha.filter(ImageFilter.GaussianBlur(blur))

    output = image.convert("RGBA")
    output.putalpha(alpha)
    destination.parent.mkdir(parents=True, exist_ok=True)
    output.save(destination)


def default_output(source: Path) -> Path:
    return source.with_name(f"{source.stem}.rgba.png")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Remove a flat background without erasing matching enclosed details."
    )
    parser.add_argument("images", nargs="+", type=Path, help="Source scene stills")
    parser.add_argument("--output", type=Path, help="Output path; valid with one source image")
    parser.add_argument("--tolerance", type=float, default=34.0, help="RGB distance threshold")
    parser.add_argument("--blur", type=float, default=1.4, help="Alpha-edge blur radius")
    args = parser.parse_args()
    if args.output and len(args.images) != 1:
        parser.error("--output requires exactly one source image")
    if args.tolerance < 0 or args.blur < 0:
        parser.error("--tolerance and --blur must be non-negative")
    return args


def main() -> int:
    args = parse_args()
    for source in args.images:
        destination = args.output or default_output(source)
        knockout(
            source,
            destination,
            tolerance=args.tolerance,
            blur=args.blur,
        )
        print(destination)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
