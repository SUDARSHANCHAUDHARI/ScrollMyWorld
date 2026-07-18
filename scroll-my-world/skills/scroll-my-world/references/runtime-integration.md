# Runtime integration

## Contents

1. Copy the runtime
2. Configuration
3. Lifecycle
4. Responsive media
5. Hosting and accessibility

## 1. Copy the runtime

Copy the three files in `assets/runtime/` without changing their relative paths:

```text
runtime/
├── scroll-core.js
├── scroll-my-world.js
└── scroll-my-world.css
```

Load the stylesheet and mount from an ES module:

```html
<link rel="stylesheet" href="/runtime/scroll-my-world.css">
<div id="world"></div>
<script type="module">
  import { mountScrollMyWorld } from '/runtime/scroll-my-world.js';
  const controller = mountScrollMyWorld(document.getElementById('world'), config);
</script>
```

## 2. Configuration

```js
const config = {
  ariaLabel: 'From leaf to finished cup',
  brand: { name: 'Pearl & Co.', href: '/' },
  diveScroll: 1.3,
  connectorScroll: 0.7,
  crossfade: 0.06,
  frameRate: 30,
  preloadRadius: 1,
  retainRadius: 2,
  sections: [
    {
      id: 'origin',
      label: 'Origin',
      eyebrow: '01 — Origin',
      title: 'It starts in the hills.',
      body: 'One concise sentence timed to this scene.',
      tags: ['Single origin', 'Hand picked'],
      accent: '#4f8a65',
      still: '/assets/origin.webp',
      clip: '/assets/origin.mp4',
      stillMobile: '/assets/origin-mobile.webp',
      clipMobile: '/assets/origin-mobile.mp4',
      scroll: 1.6,
      linger: 0.35,
    },
  ],
  connectors: ['/assets/connector-1.mp4'],
  connectorsMobile: ['/assets/connector-1-mobile.mp4'],
};
```

`scroll` overrides scene duration in viewport-height units. `linger` remaps the middle of that scene without changing its endpoint frames. Keep `linger ≤ 0.6` unless a deliberate near-pause is desired.

Theme with custom properties on the mount container:

```css
#world {
  --smw-bg: #f3eee5;
  --smw-ink: #17181d;
  --smw-ink-soft: #5b5c62;
  --smw-accent: #d95f40;
}
```

## 3. Lifecycle

`mountScrollMyWorld` returns:

```js
{
  destroy(),
  refresh(),
  jumpTo(sectionIndex),
  get activeSegmentIndex()
}
```

Call `destroy()` during a React effect cleanup, Vue `onUnmounted`, or any route transition. It aborts pending fetches, removes global listeners, cancels animation work, pauses videos, revokes Blob URLs, and removes the mounted journey.

The runtime is container-relative: its viewport is sticky within the generated root height. Content can appear before and after the journey without global fixed layers taking over the page.

## 4. Responsive media

Mobile mode activates for a coarse pointer or viewport up to 860 pixels wide. The runtime:

- selects `clipMobile` and `stillMobile` when available;
- reloads already-mounted media when the responsive mode changes;
- coalesces seeks while a decoder is busy;
- keeps the still visible until the video paints;
- primes loaded phone videos after the first user gesture;
- keeps only the active media neighborhood in memory.

If a mobile clip fails to load, it retries the desktop clip. Missing mobile media never makes a desktop clip invalid.

## 5. Hosting and accessibility

- Serve files over HTTP because clips are loaded with `fetch`; `file://` is not supported.
- Configure the server to return the correct video and module MIME types.
- Under `prefers-reduced-motion`, the runtime does not fetch video. It crossfades still posters instead.
- Section navigation uses native buttons and every journey starts with an `h1`.
- Keep CTA labels descriptive and use `https`, `mailto`, `tel`, fragment, or root-relative URLs.
- Verify keyboard operation and DOM state without screenshots or browser recordings.
