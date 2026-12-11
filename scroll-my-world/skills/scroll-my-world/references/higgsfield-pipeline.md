# Higgsfield production pipeline

## Contents

1. Preflight and budget
2. Workspace and model profile
3. Scene stills
4. Sequential forward chain
5. Diorama dive-and-connector chain
6. Encoding and seam validation
7. Native portrait chain
8. Recovery

Use this reference only for Higgsfield-backed production. Read `generation-workflow.md`
first to choose the camera architecture and obtain approval for the expected credit spend.
The CLI changes over time, so run `higgsfield model get` before copying model flags.

## 1. Preflight and budget

Install and authenticate the official CLI if needed:

```bash
npm install -g @higgsfield/cli
higgsfield auth login
```

Authentication is interactive. Do not attempt to capture, copy, or commit its credentials.
Confirm the selected workspace and inspect the current schemas:

```bash
higgsfield version
higgsfield workspace list
higgsfield model get gpt_image_2
higgsfield model get seedance_2_0
higgsfield model get seedance_2_0_mini
higgsfield model get kling3_0
```

Use `higgsfield generate cost MODEL` with the same duration, resolution, mode, and media
shape planned for the real job when the installed CLI supports estimation. Otherwise,
measure the balance before and after one still and one representative video. Calculate:

```text
sequential: N stills + N videos per orientation
diorama:   N stills + (2N - 1) videos per orientation
headroom:  add 15–25% for rerolls
mobile:    add a complete second video chain
```

Show the estimate and stop for approval before creating paid jobs.

## 2. Workspace and model profile

Use task-specific paths and bash 3.2-compatible syntax:

```bash
SMW_WORK="${TMPDIR:-/tmp}/scroll-my-world-project"
SMW_ASSETS="./public/scroll-world"
SMW_NAMES="origin craft service finale"
SMW_MODEL="seedance_2_0"
SMW_SKILL_DIR="/absolute/path/to/installed/scroll-my-world"
mkdir -p "$SMW_WORK" "$SMW_ASSETS/video"

case "$SMW_MODEL" in
  kling3_0)
    SMW_VIDEO_FLAGS="--mode std --sound off"
    SMW_LEG_DURATION=10
    SMW_CONNECTOR_DURATION=5
    ;;
  seedance_2_0_mini)
    SMW_VIDEO_FLAGS="--resolution 720p --generate_audio false"
    SMW_LEG_DURATION=8
    SMW_CONNECTOR_DURATION=5
    ;;
  *)
    SMW_VIDEO_FLAGS="--mode std --resolution 1080p --generate_audio false"
    SMW_LEG_DURATION=8
    SMW_CONNECTOR_DURATION=5
    ;;
esac

smw_download_result() {
  smw_json="$1"
  smw_output="$2"
  smw_url=$(jq -r \
    'if type == "array" then .[0].result_url else .result_url end // empty' \
    "$smw_json")
  [ -n "$smw_url" ] && curl --proto '=https' --proto-redir '=https' -fsSL "$smw_url" -o "$smw_output"
}
```

Use one video model for the whole chain. `seedance_2_0`, `seedance_2_0_mini`, and
`kling3_0` currently expose both start- and end-image inputs. Requalify them from the live
schema. A generic image reference is not a frame lock.

Generation can take minutes. Start long commands through the host agent's background job
facility and poll them. Do not hold an interactive foreground tool call open indefinitely.

## 3. Scene stills

Create one `$SMW_WORK/still_NAME.txt` prompt per scene using `prompt-patterns.md`. Keep the
approved visual preamble byte-identical.

Higgsfield still function:

```bash
smw_generate_still() {
  smw_name="$1"
  higgsfield generate create gpt_image_2 \
    --prompt "$(cat "$SMW_WORK/still_$smw_name.txt")" \
    --aspect_ratio 3:2 --resolution 2k --quality high \
    --wait --wait-timeout 15m --json \
    > "$SMW_WORK/still_$smw_name.json" \
    2> "$SMW_WORK/still_$smw_name.err"

  smw_download_result \
    "$SMW_WORK/still_$smw_name.json" \
    "$SMW_WORK/still_$smw_name.png"
}
```

Run a bounded batch, then review all stills together before generating motion. Retry only
failed or off-style scenes.

When Codex image generation is available and the user chooses subscription-billed stills,
generate every still with that one source. When launching the Codex CLI from another agent:

```bash
codex exec -C "$SMW_WORK" -s workspace-write --skip-git-repo-check \
  'Use the image generation tool ($imagegen) to generate the approved scene prompt. Save the final image as ./still_origin.png. Do not do anything else.'
```

Pass the full approved prompt in the actual request. Do not mix Higgsfield and Codex stills
inside one build because their rendering character can drift.

For floating dioramas, optionally remove the flat background from poster copies:

```bash
python3 "$SMW_SKILL_DIR/scripts/knockout.py" "$SMW_WORK/still_origin.png"
```

Keep the original solid-background PNGs for video start frames.

## 4. Sequential forward chain

Use this architecture for grounded, realistic, or first-person journeys. Create
`$SMW_WORK/leg_NAME.txt` prompts. The first leg starts from the first scene still; every
later leg starts from the true final decoded frame of its predecessor. Do not use an end
image.

```bash
smw_generate_leg() {
  smw_name="$1"
  smw_start="$2"
  higgsfield generate create "$SMW_MODEL" \
    --prompt "$(cat "$SMW_WORK/leg_$smw_name.txt")" \
    --start-image "$smw_start" \
    $SMW_VIDEO_FLAGS --aspect_ratio 16:9 --duration "$SMW_LEG_DURATION" \
    --wait --wait-timeout 25m --json \
    > "$SMW_WORK/leg_$smw_name.json" \
    2> "$SMW_WORK/leg_$smw_name.err"

  smw_download_result \
    "$SMW_WORK/leg_$smw_name.json" \
    "$SMW_WORK/leg_$smw_name.mp4"
}
```

Generate legs sequentially. After each leg:

```bash
python3 "$SMW_SKILL_DIR/scripts/extract_boundary_frame.py" \
  "$SMW_WORK/leg_origin.mp4" "$SMW_WORK/last_origin.png" --position last
```

Review terminal motion before using the frame downstream. It must end in the same calm
forward drift that the next prompt continues.

## 5. Diorama dive-and-connector chain

Use this architecture only when aerial pull-outs are part of a miniature or map-like
world. Create `dive_NAME.txt` and `connector_INDEX.txt` prompts.

Generate dives from their solid-background stills:

```bash
smw_generate_dive() {
  smw_name="$1"
  higgsfield generate create "$SMW_MODEL" \
    --prompt "$(cat "$SMW_WORK/dive_$smw_name.txt")" \
    --start-image "$SMW_WORK/still_$smw_name.png" \
    $SMW_VIDEO_FLAGS --aspect_ratio 16:9 --duration "$SMW_LEG_DURATION" \
    --wait --wait-timeout 25m --json \
    > "$SMW_WORK/dive_$smw_name.json" \
    2> "$SMW_WORK/dive_$smw_name.err"
  smw_download_result \
    "$SMW_WORK/dive_$smw_name.json" \
    "$SMW_WORK/dive_$smw_name.mp4"
}
```

Extract the true boundaries from the downloaded rendered dives:

```bash
python3 "$SMW_SKILL_DIR/scripts/extract_boundary_frame.py" \
  "$SMW_WORK/dive_origin.mp4" "$SMW_WORK/last_origin.png" --position last
python3 "$SMW_SKILL_DIR/scripts/extract_boundary_frame.py" \
  "$SMW_WORK/dive_craft.mp4" "$SMW_WORK/first_craft.png" --position first
```

Generate the connector from those exact local files:

```bash
higgsfield generate create "$SMW_MODEL" \
  --prompt "$(cat "$SMW_WORK/connector_1.txt")" \
  --start-image "$SMW_WORK/last_origin.png" \
  --end-image "$SMW_WORK/first_craft.png" \
  $SMW_VIDEO_FLAGS --aspect_ratio 16:9 --duration "$SMW_CONNECTOR_DURATION" \
  --wait --wait-timeout 25m --json \
  > "$SMW_WORK/connector_1.json" \
  2> "$SMW_WORK/connector_1.err"
smw_download_result \
  "$SMW_WORK/connector_1.json" \
  "$SMW_WORK/connector_1.mp4"
```

Never substitute the original still for either connector endpoint.

## 6. Encoding and seam validation

Encode at the source's native dimensions. Do not upscale Kling or draft output:

```bash
ffmpeg -v error -y -i "$SMW_WORK/dive_origin.mp4" -an \
  -vf "unsharp=5:5:0.8:5:5:0.0" \
  -c:v libx264 -preset slow -crf 20 -pix_fmt yuv420p \
  -g 8 -keyint_min 8 -sc_threshold 0 -movflags +faststart \
  "$SMW_ASSETS/video/origin.mp4"
```

Build a seam manifest described in `asset-contract.md`, then validate final encoded files:

```bash
python3 "$SMW_SKILL_DIR/scripts/validate_seams.py" \
  --manifest "$SMW_ASSETS/seams.json" \
  --threshold 0.985 \
  --report "$SMW_ASSETS/seam-report.json"
```

Do not ship a failed seam. The bundled runtime's crossfade masks tiny codec differences;
it cannot repair a different image or reversed camera velocity.

## 7. Native portrait chain

When approved, repeat the complete selected architecture in 9:16:

1. Generate portrait-composed stills or composite the approved subject onto a 1080×1920
   canvas with the focal point in the phone safe area.
2. Generate every portrait leg, dive, and connector using `--aspect_ratio 9:16`.
3. Extract portrait boundaries only from portrait neighbors.
4. Encode with `scale=720:-2`, `-g 4`, and `-crf 23`.
5. Extract a portrait poster matching the first frame of every mobile clip.
6. Wire `clipMobile`, `stillMobile`, and `connectorsMobile` in the runtime config.

A center-cropped landscape encode is an explicitly approved fallback, not the native
mobile deliverable.

## 8. Recovery

- For an expired session, ask the user to run `higgsfield auth login`.
- For a transient generation failure, retry only that job.
- For an off-style still, fix it before paying for its video.
- For bad terminal motion, rerender the current leg before chaining its frame.
- For exhausted credits, preserve completed sources and wait for the user's decision.
- For a changed model schema, update the command from `higgsfield model get`; never guess.
