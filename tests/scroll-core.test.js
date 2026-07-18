import test from 'node:test';
import assert from 'node:assert/strict';

import {
  buildTimeline,
  frameAt,
  remapLinger,
  selectMediaSource,
} from '../scroll-my-world/skills/scroll-my-world/assets/runtime/scroll-core.js';

const sections = [
  { id: 'origin', clip: 'origin.mp4', clipMobile: 'origin-mobile.mp4', still: 'origin.webp' },
  { id: 'craft', clip: 'craft.mp4', still: 'craft.webp' },
  { id: 'finale', clip: 'finale.mp4', still: 'finale.webp' },
];

test('buildTimeline interleaves available connectors and preserves section positions', () => {
  const timeline = buildTimeline({
    sections,
    connectors: ['origin-craft.mp4', null],
    diveScroll: 1.25,
    connectorScroll: 0.5,
  });

  assert.deepEqual(
    timeline.segments.map(({ kind, sectionIndex, start, end }) => ({ kind, sectionIndex, start, end })),
    [
      { kind: 'scene', sectionIndex: 0, start: 0, end: 1.25 },
      { kind: 'connector', sectionIndex: 0, start: 1.25, end: 1.75 },
      { kind: 'scene', sectionIndex: 1, start: 1.75, end: 3 },
      { kind: 'scene', sectionIndex: 2, start: 3, end: 4.25 },
    ],
  );
  assert.deepEqual(timeline.sectionSegmentIndexes, [0, 2, 3]);
  assert.equal(timeline.totalScroll, 4.25);
});

test('buildTimeline rejects missing scene clips and duplicate section ids', () => {
  assert.throws(
    () => buildTimeline({ sections: [{ id: 'empty' }] }),
    /clip/i,
  );
  assert.throws(
    () => buildTimeline({ sections: [{ id: 'same', clip: 'a.mp4' }, { id: 'same', clip: 'b.mp4' }] }),
    /unique/i,
  );
});

test('frameAt performs a real two-layer crossfade before a seam', () => {
  const timeline = buildTimeline({ sections: sections.slice(0, 2), diveScroll: 1 });

  const before = frameAt(timeline, 0.8, { crossfade: 0.2 });
  assert.deepEqual(before.layers.map(layer => [layer.segmentIndex, layer.opacity]), [[0, 1], [1, 0]]);

  const middle = frameAt(timeline, 0.9, { crossfade: 0.2 });
  assert.equal(middle.layers[0].segmentIndex, 0);
  assert.equal(middle.layers[1].segmentIndex, 1);
  assert.ok(Math.abs(middle.layers[0].opacity - 0.5) < 1e-9);
  assert.ok(Math.abs(middle.layers[1].opacity - 0.5) < 1e-9);
  assert.equal(middle.layers[1].progress, 0);

  const seam = frameAt(timeline, 1, { crossfade: 0.2 });
  assert.deepEqual(seam.layers.map(layer => [layer.segmentIndex, layer.opacity]), [[1, 1]]);
});

test('frameAt clamps the journey and leaves the finale visible at completion', () => {
  const timeline = buildTimeline({ sections: sections.slice(0, 2), diveScroll: 1 });

  assert.equal(frameAt(timeline, -10).activeSegmentIndex, 0);
  const finalFrame = frameAt(timeline, 99);
  assert.equal(finalFrame.activeSegmentIndex, 1);
  assert.equal(finalFrame.layers[0].progress, 1);
  assert.equal(finalFrame.layers[0].opacity, 1);
});

test('remapLinger preserves seam endpoints and slows the midpoint', () => {
  assert.equal(remapLinger(0, 0.6), 0);
  assert.equal(remapLinger(0.5, 0.6), 0.5);
  assert.equal(remapLinger(1, 0.6), 1);
  assert.ok(remapLinger(0.4, 0.6) > 0.4);
  assert.ok(remapLinger(0.6, 0.6) < 0.6);
});

test('selectMediaSource uses complete mobile variants and deterministic fallbacks', () => {
  assert.deepEqual(selectMediaSource(sections[0], true), {
    clip: 'origin-mobile.mp4',
    still: 'origin.webp',
    variant: 'mobile',
  });
  assert.deepEqual(selectMediaSource(sections[1], true), {
    clip: 'craft.mp4',
    still: 'craft.webp',
    variant: 'desktop',
  });
  assert.deepEqual(selectMediaSource({
    clip: 'x.mp4',
    clipMobile: 'x-mobile.mp4',
    still: 'x.webp',
    stillMobile: 'x-mobile.webp',
  }, true), {
    clip: 'x-mobile.mp4',
    still: 'x-mobile.webp',
    variant: 'mobile',
  });
});
