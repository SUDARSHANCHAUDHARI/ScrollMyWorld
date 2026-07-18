const DEFAULT_DIVE_SCROLL = 1.3;
const DEFAULT_CONNECTOR_SCROLL = 0.9;

export function clamp(value, min = 0, max = 1) {
  return Math.min(max, Math.max(min, value));
}

export function smoothstep(value) {
  const x = clamp(value);
  return x * x * (3 - 2 * x);
}

export function remapLinger(progress, amount = 0) {
  const x = clamp(progress);
  const linger = clamp(amount);
  const centered = x - 0.5;
  const eased = 4 * centered * centered * centered + 0.5;
  return (1 - linger) * x + linger * eased;
}

export function selectMediaSource(media, preferMobile = false) {
  const useMobile = Boolean(preferMobile && media.clipMobile);
  return {
    clip: useMobile ? media.clipMobile : media.clip,
    still: useMobile && media.stillMobile ? media.stillMobile : media.still,
    variant: useMobile ? 'mobile' : 'desktop',
  };
}

export function buildTimeline({
  sections,
  connectors = [],
  connectorsMobile = [],
  diveScroll = DEFAULT_DIVE_SCROLL,
  connectorScroll = DEFAULT_CONNECTOR_SCROLL,
} = {}) {
  if (!Array.isArray(sections) || sections.length === 0) {
    throw new TypeError('At least one section is required.');
  }

  const ids = new Set();
  for (const [index, section] of sections.entries()) {
    if (!section || typeof section !== 'object') {
      throw new TypeError(`Section ${index} must be an object.`);
    }
    if (!section.id || ids.has(section.id)) {
      throw new TypeError('Every section must have a unique non-empty id.');
    }
    if (!section.clip) {
      throw new TypeError(`Section "${section.id}" must provide a clip.`);
    }
    ids.add(section.id);
  }

  const defaultSceneWeight = positiveNumber(diveScroll, 'diveScroll');
  const connectorWeight = positiveNumber(connectorScroll, 'connectorScroll');
  const segments = [];
  const sectionSegmentIndexes = [];
  let cursor = 0;

  sections.forEach((section, sectionIndex) => {
    const weight = section.scroll == null
      ? defaultSceneWeight
      : positiveNumber(section.scroll, `sections[${sectionIndex}].scroll`);
    const scene = {
      id: section.id,
      kind: 'scene',
      sectionIndex,
      media: section,
      linger: clamp(Number(section.linger) || 0),
      start: cursor,
      end: cursor + weight,
      weight,
    };
    sectionSegmentIndexes.push(segments.length);
    segments.push(scene);
    cursor = scene.end;

    const connectorClip = connectors[sectionIndex];
    if (sectionIndex < sections.length - 1 && connectorClip) {
      const next = sections[sectionIndex + 1];
      const connector = {
        id: `${section.id}--${next.id}`,
        kind: 'connector',
        sectionIndex,
        media: {
          clip: connectorClip,
          clipMobile: connectorsMobile[sectionIndex],
          still: next.still,
          stillMobile: next.stillMobile,
        },
        linger: 0,
        start: cursor,
        end: cursor + connectorWeight,
        weight: connectorWeight,
      };
      segments.push(connector);
      cursor = connector.end;
    }
  });

  return {
    segments,
    sectionSegmentIndexes,
    totalScroll: cursor,
  };
}

export function frameAt(timeline, scrollPosition, { crossfade = 0.06 } = {}) {
  if (!timeline?.segments?.length || !(timeline.totalScroll > 0)) {
    throw new TypeError('A non-empty timeline is required.');
  }

  const position = clamp(Number(scrollPosition) || 0, 0, timeline.totalScroll);
  const segments = timeline.segments;
  let activeSegmentIndex = segments.length - 1;
  for (let index = 0; index < segments.length; index += 1) {
    if (position < segments[index].end || index === segments.length - 1) {
      activeSegmentIndex = index;
      break;
    }
  }

  const active = segments[activeSegmentIndex];
  const progress = segmentProgress(active, position);
  const layers = [createLayer(active, activeSegmentIndex, progress, 1)];
  const fadeWidth = Math.max(0, Number(crossfade) || 0);

  if (fadeWidth > 0 && activeSegmentIndex < segments.length - 1) {
    const effectiveFade = Math.min(fadeWidth, active.weight);
    const fadeStart = active.end - effectiveFade;
    if (position >= fadeStart) {
      const incomingOpacity = smoothstep((position - fadeStart) / effectiveFade);
      layers[0].opacity = 1 - incomingOpacity;
      layers.push(createLayer(segments[activeSegmentIndex + 1], activeSegmentIndex + 1, 0, incomingOpacity));
    }
  }

  return { activeSegmentIndex, position, layers };
}

function segmentProgress(segment, position) {
  const linear = clamp((position - segment.start) / segment.weight);
  return segment.kind === 'scene' ? remapLinger(linear, segment.linger) : linear;
}

function createLayer(segment, segmentIndex, progress, opacity) {
  return {
    segmentIndex,
    sectionIndex: segment.sectionIndex,
    kind: segment.kind,
    progress,
    opacity,
  };
}

function positiveNumber(value, label) {
  const number = Number(value);
  if (!Number.isFinite(number) || number <= 0) {
    throw new TypeError(`${label} must be a positive number.`);
  }
  return number;
}
