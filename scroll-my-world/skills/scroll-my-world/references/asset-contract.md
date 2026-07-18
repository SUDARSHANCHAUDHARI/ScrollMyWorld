# Asset and seam contract

## Contents

1. Boundary invariant
2. Exact frame extraction
3. Encoding
4. Seam manifest
5. Validation interpretation
6. Runtime constraints

## 1. Boundary invariant

For adjacent deliverables `A` and `B`:

```text
decoded_final_frame(A) ≈ decoded_first_frame(B)
camera_velocity_at_end(A) continues camera_velocity_at_start(B)
```

Image equality prevents a pop. Velocity continuity prevents a rewind-like stutter. Both must hold when scrolling forward and backward.

If a chosen handoff occurs before a source clip's final frame, trim the encoded left clip so that handoff becomes its final decoded frame. Do not extract a frame 150 ms before the end while leaving the remaining 150 ms in playback.

## 2. Exact frame extraction

Use the bundled script, which counts decoded frames and selects frame `N-1`:

```bash
python3 scripts/extract_boundary_frame.py source.mp4 boundary.png --position last
python3 scripts/extract_boundary_frame.py next.mp4 next-first.png --position first
```

Pass local boundary files to the video provider. Do not pass job identifiers when the provider expects media files.

## 3. Encoding

Encode at the source's native dimensions. Do not upscale a 720p render to 1080p.

Desktop baseline:

```bash
ffmpeg -i source.mp4 -an \
  -c:v libx264 -preset slow -crf 20 -pix_fmt yuv420p \
  -g 8 -keyint_min 8 -sc_threshold 0 -movflags +faststart output.mp4
```

Native portrait baseline:

```bash
ffmpeg -i portrait-source.mp4 -an -vf "scale=720:-2" \
  -c:v libx264 -preset slow -crf 23 -pix_fmt yuv420p \
  -g 4 -keyint_min 4 -sc_threshold 0 -movflags +faststart output-mobile.mp4
```

The runtime fetches each active clip into a Blob, so it does not require host byte-range support. A small GOP still reduces seek decoding work, especially on phones.

Run validation after encoding because independent encodes can change boundary pixels even when their source images match.

## 4. Seam manifest

Paths are relative to the manifest:

```json
{
  "seams": [
    { "left": "origin.mp4", "right": "connector-1.mp4" },
    { "left": "connector-1.mp4", "right": "craft.mp4" },
    { "left": "origin-mobile.mp4", "right": "connector-1-mobile.mp4" }
  ]
}
```

Validate and save a report:

```bash
python3 scripts/validate_seams.py \
  --manifest assets/seams.json \
  --threshold 0.985 \
  --report artifacts/seam-report.json
```

Exit codes:

- `0`: every seam passed.
- `1`: at least one decoded boundary fell below the threshold.
- `2`: inputs, tooling, or decoding prevented validation.

## 5. Validation interpretation

SSIM is an objective guardrail, not artistic approval.

- `1.0`: decoded frames are structurally identical.
- `≥ 0.985`: default acceptable boundary; inspect if the scene has high-contrast edges.
- `< 0.985`: treat as a failed seam.

A passing SSIM score cannot detect velocity reversal. Review terminal motion from existing user-provided files and keep the prompt handoff clauses consistent.

## 6. Runtime constraints

- Every section requires a unique `id` and desktop `clip`.
- Mobile variants fall back as a set: a mobile clip may reuse the desktop poster, but a mobile poster alone does not select mobile mode.
- The runtime retains only a configurable neighborhood of Blob-backed clips and revokes released object URLs.
- `frameRate` controls how far before `duration` the engine seeks for the last displayed frame. Set it to the encoded frame rate.
- Crossfade width is measured in viewport-heights of scroll and should stay short, typically `0.04–0.10`.
