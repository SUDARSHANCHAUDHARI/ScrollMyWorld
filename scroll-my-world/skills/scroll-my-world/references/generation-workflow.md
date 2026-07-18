# Generation workflow

## Contents

1. Intake
2. Provider qualification
3. Architecture selection
4. Rendering order
5. Mobile decision
6. Failure handling

## 1. Intake

Record a compact build brief:

- `subject`: product, business, place, or idea plus a one-line journey.
- `brand`: display name, tone, four to six named hex colors, background, and accent.
- `style`: one visual preamble reused verbatim across all stills.
- `sections`: ordered `id`, scene subject, label, eyebrow, title, body, tags, and optional final CTA.
- `mobile`: desktop only or desktop plus a complete native portrait chain.
- `provider`: still model, video model, authentication state, balance, and measured unit cost.

Ask the subject openly. Propose journey beats from the subject's real value chain rather than offering a generic industry menu.

## 2. Provider qualification

Treat model capability as the selection gate:

- Sequential architecture requires start-image conditioning for every clip after the first.
- Dive-and-connector architecture requires start-image conditioning for dives and both start-image and end-image conditioning for connectors.
- Reference-image conditioning is not frame locking. Reject a model whose schema exposes only a generic reference image.

For Higgsfield, inspect the live schema before rendering:

```bash
higgsfield model get MODEL_ID
higgsfield workspace list
```

Read `higgsfield-pipeline.md` for the current command shapes. Prefer
`higgsfield generate cost MODEL` with representative flags when the installed CLI
supports it. Fall back to balance calibration only when cost estimation is unavailable.

Historically useful model identifiers include `seedance_2_0`, `seedance_2_0_mini`, and `kling3_0`, but schemas, flags, availability, and pricing can change. Query them instead of copying stale flags.

Use one model across a chain. Different renderers can preserve position while still introducing visible grain, color, or motion-character changes.

When pricing is unavailable, measure balance before and after one representative still and one short video. Extrapolate the chosen architecture plus 15–25% reroll headroom. Stop for explicit approval before the batch.

## 3. Architecture selection

### Sequential forward chain

Use for grounded or realistic journeys.

1. Generate the first leg from the first still.
2. Extract that leg's true final decoded frame.
3. Use the extracted frame as the next leg's start image.
4. Continue sequentially without end images.
5. End each prompt with a calm forward drift and begin the next by continuing it.

Cost: `N` videos per orientation. Trade-off: generation cannot be parallelized.

### Dive plus connector chain

Use only when aerial pull-outs belong to the art direction.

1. Generate all scene dives from their stills.
2. Extract the true final frame of dive `i` and first frame of dive `i+1`.
3. Generate a connector using those exact files as its start and end images.
4. Validate `dive i → connector i` and `connector i → dive i+1` after final encoding.

Cost: `N` dives plus `N-1` connectors per orientation. Advantage: most jobs can run concurrently.

## 4. Rendering order

1. Approve copy, palette, story beats, architecture, and budget.
2. Generate stills and review them as a set.
3. Generate a low-cost preview chain when available.
4. Generate final video sources.
5. Extract exact boundary frames with `extract_boundary_frame.py`.
6. Generate dependent clips.
7. Encode final deliverables.
8. Validate decoded deliverables with `validate_seams.py`.
9. Integrate only validated asset paths.

Run long generation jobs detached and poll their status. Limit concurrency to the provider's documented capacity. Retry individual transient failures rather than restarting successful work.

## 5. Mobile decision

Native mobile is a complete second chain:

- create portrait-composed start images;
- render every scene and connector at 9:16;
- extract and validate portrait boundaries against portrait neighbors;
- encode approximately 720 pixels wide with a tighter GOP;
- provide portrait posters that match each portrait clip's first frame.

Never mix native portrait and cropped landscape segments inside one chain. If the user accepts a crop fallback, label it clearly and verify the focal subject survives the crop.

## 6. Failure handling

- Off-style still: regenerate before video.
- Bad terminal motion: rerender the current leg before using its frame downstream.
- Content-filter false positive: simplify trigger wording, retry, then discuss a provider exception with the user.
- Credit exhaustion: preserve completed jobs and resume after the user decides how to proceed.
- Failed seam: inspect decoded boundary images, repair the handoff or trim, and revalidate.
