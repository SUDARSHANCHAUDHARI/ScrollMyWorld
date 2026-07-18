# Prompt patterns

Keep the visual preamble byte-identical across a build. Replace bracketed fields but do not paraphrase the approved preamble from scene to scene.

## Shared still preamble

```text
[ART DIRECTION]. Cohesive palette of [NAMED HEX COLORS]. [LIGHTING AND MATERIALS].
Centered composition with the focal subject clear at first glance. No text, letters,
numbers, captions, watermarks, or logos.
```

For floating miniatures, add a flat background color and contact shadow. For photoreal architecture, use full-bleed compositions and avoid passing a previous room as a style reference when that would clone its geometry.

## Scene still

```text
[SHARED PREAMBLE]
Scene: [CONCRETE LOCATION OR OBJECT]. Include [THREE TO SIX SPECIFIC PROPS OR ACTIONS]
that communicate [THIS STORY BEAT]. Keep the main destination near the visual center.
```

## Sequential leg

```text
One continuous cinematic camera move with no cuts. Continue the same slow, steady
forward glide from the supplied start frame. [OPTIONAL MID-LEG ORBIT, CRANE, LATERAL
TRACK, OR REVEAL]. Move through [SCENE] toward [FOCAL DESTINATION]. In the final second,
settle into a slow, steady forward drift toward [NEXT OPENING OR DIRECTION].
[SHARED STYLE TAIL]. No text or captions.
```

The first and final motion clauses form the velocity handoff. Keep them consistent in adjacent prompts.

## Diorama dive

```text
One continuous cinematic camera move with no cuts. Begin outside the complete miniature
[SCENE]. Glide forward and descend toward [FOCAL POINT]. Reveal the interior naturally
by opening the miniature structure or flying through an existing opening. [SHARED STYLE
TAIL]. Smooth motion and subtle parallax. No text or captions.
```

## Aerial connector

```text
One continuous cinematic camera move with no cuts. Begin exactly from the supplied final
frame of [SCENE A]. Pull out in a way that belongs to this miniature-world art direction,
travel across the connected world, and arrive exactly at the supplied first frame of
[SCENE B]. [SHARED STYLE TAIL]. No text or captions.
```

Use connectors only when the pull-out is intentional. Do not apply this grammar to grounded walkthroughs.

## Portrait clause

Add this before the scene description for the native mobile chain:

```text
Vertical 9:16 portrait composition designed for a phone, with the focal destination
inside the central safe area and deliberate space for interface copy near the bottom.
```

Portrait prompts do not replace portrait boundary validation.

## Section copy

For each scene, prepare the runtime copy at the same time as the visual prompt:

- `id`: short kebab-case identifier.
- `label`: compact navigation name.
- `eyebrow`: two to four words identifying the beat.
- `title`: three to six words; the first is the hero promise and the last is the payoff.
- `body`: one plain-spoken sentence from the visitor's point of view.
- `tags`: zero to three short proof points.
- `cta`: normally reserved for the final scene.

Keep visible text out of generated media. Put readable brand and CTA copy in semantic HTML.
