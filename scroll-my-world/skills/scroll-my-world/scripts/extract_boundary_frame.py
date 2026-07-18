#!/usr/bin/env python3
"""Extract the exact first or final decoded video frame."""

from __future__ import annotations

import argparse
import pathlib
import shutil
import sys

from validate_seams import extract_frame, probe_video


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=pathlib.Path)
    parser.add_argument("output", type=pathlib.Path)
    parser.add_argument("--position", choices=("first", "last"), default="last")
    parser.add_argument("--ffmpeg", default="ffmpeg")
    parser.add_argument("--ffprobe", default="ffprobe")
    args = parser.parse_args(argv or sys.argv[1:])

    if not shutil.which(args.ffmpeg) or not shutil.which(args.ffprobe):
        print("error: ffmpeg and ffprobe are required", file=sys.stderr)
        return 2
    source = args.input.expanduser().resolve()
    if not source.is_file():
        print(f"error: input does not exist: {source}", file=sys.stderr)
        return 2

    info = probe_video(source, args.ffprobe)
    frame_index = 0 if args.position == "first" else info["frames"] - 1
    destination = args.output.expanduser().resolve()
    destination.parent.mkdir(parents=True, exist_ok=True)
    extract_frame(source, frame_index, destination, args.ffmpeg)
    print(f"Extracted frame {frame_index} of {info['frames']} to {destination}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
