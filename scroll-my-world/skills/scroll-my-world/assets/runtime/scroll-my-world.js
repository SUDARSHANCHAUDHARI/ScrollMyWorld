import {
  buildTimeline,
  clamp,
  frameAt,
  selectMediaSource,
  smoothstep,
} from './scroll-core.js';

export function mountScrollMyWorld(container, config) {
  if (!container || typeof container.append !== 'function') {
    throw new TypeError('mountScrollMyWorld requires a DOM container.');
  }

  const timeline = buildTimeline(config);
  const doc = container.ownerDocument;
  const win = doc.defaultView;
  if (!win) throw new TypeError('The container must belong to a browser document.');

  const reduceMotionQuery = win.matchMedia('(prefers-reduced-motion: reduce)');
  const smallViewportQuery = win.matchMedia('(max-width: 860px)');
  const coarsePointerQuery = win.matchMedia('(hover: none) and (pointer: coarse)');
  const preferMobile = () => coarsePointerQuery.matches || smallViewportQuery.matches;
  const life = new AbortController();
  const preloadRadius = nonNegativeInteger(config.preloadRadius, 1);
  const retainRadius = Math.max(preloadRadius, nonNegativeInteger(config.retainRadius, 2));
  const crossfade = Math.max(0, Number(config.crossfade ?? 0.06));
  const frameRate = positiveNumber(config.frameRate ?? 30, 'frameRate');
  const endFrameGuard = 1 / frameRate;

  let viewportHeight = Math.max(1, win.innerHeight);
  let layoutWidth = win.innerWidth;
  let rootStart = 0;
  let animationFrame = 0;
  let destroyed = false;
  let currentSegmentIndex = 0;
  let userReady = false;

  const root = element(doc, 'section', 'smw-root');
  root.dataset.scrollMyWorld = '';
  root.setAttribute('aria-label', config.ariaLabel || `${config.brand?.name || 'Brand'} story`);

  const viewport = element(doc, 'div', 'smw-viewport');
  const stage = element(doc, 'div', 'smw-stage');
  stage.setAttribute('aria-hidden', 'true');
  const shade = element(doc, 'div', 'smw-shade');
  const copyLayer = element(doc, 'div', 'smw-copy-layer');
  const { element: header, navButtons } = buildHeader(doc, config, jumpToSection);
  const progress = element(doc, 'div', 'smw-progress');
  const progressBar = element(doc, 'span', 'smw-progress__bar');
  progress.setAttribute('aria-hidden', 'true');
  progress.append(progressBar);

  viewport.append(stage, shade, copyLayer, header, progress);
  root.append(viewport);
  container.append(root);

  const sceneStates = timeline.segments.map((segment, segmentIndex) => {
    const scene = element(doc, 'div', 'smw-scene');
    scene.dataset.segment = segment.id;
    scene.style.zIndex = String(segmentIndex + 1);
    const still = element(doc, 'img', 'smw-scene__still');
    still.alt = '';
    still.decoding = 'async';
    still.draggable = false;
    updatePoster(still, selectMediaSource(segment.media, preferMobile()).still);
    scene.append(still);
    stage.append(scene);
    return {
      segment,
      element: scene,
      still,
      video: null,
      objectUrl: null,
      sourceKey: null,
      failedSources: new Set(),
      fetchController: null,
      ready: false,
      targetProgress: 0,
      painted: false,
    };
  });

  const copyStates = config.sections.map((section, sectionIndex) => {
    const article = element(doc, 'article', 'smw-copy');
    article.dataset.section = section.id;
    article.style.setProperty('--smw-section-accent', section.accent || 'var(--smw-accent)');

    if (section.eyebrow) appendText(doc, article, 'p', 'smw-copy__eyebrow', section.eyebrow);
    appendText(doc, article, sectionIndex === 0 ? 'h1' : 'h2', 'smw-copy__title', section.title || section.label || section.id);
    if (section.body) appendText(doc, article, 'p', 'smw-copy__body', section.body);
    if (Array.isArray(section.tags) && section.tags.length) article.append(buildTags(doc, section.tags));
    if (section.cta) article.append(buildActions(doc, section.cta));

    article.setAttribute('aria-hidden', 'true');
    copyLayer.append(article);
    return article;
  });

  function layout() {
    if (destroyed) return;
    viewportHeight = Math.max(1, win.innerHeight);
    layoutWidth = win.innerWidth;
    root.style.setProperty('--smw-journey-height', `${timeline.totalScroll * viewportHeight + viewportHeight}px`);
    rootStart = win.scrollY + root.getBoundingClientRect().top;
    render();
  }

  function render() {
    if (destroyed) return;
    const localPixels = clamp(win.scrollY - rootStart, 0, timeline.totalScroll * viewportHeight);
    const scrollPosition = localPixels / viewportHeight;
    const frame = frameAt(timeline, scrollPosition, { crossfade });
    currentSegmentIndex = frame.activeSegmentIndex;

    for (const state of sceneStates) {
      state.element.style.opacity = '0';
      state.element.style.pointerEvents = 'none';
    }
    for (const layer of frame.layers) {
      const state = sceneStates[layer.segmentIndex];
      state.element.style.opacity = String(layer.opacity);
      state.element.style.zIndex = String(100 + layer.segmentIndex);
      state.targetProgress = layer.progress;
      seekToTarget(state);
    }

    updateCopy(scrollPosition);
    updateNavigation(frame, scrollPosition);
    progressBar.style.transform = `scaleX(${timeline.totalScroll ? scrollPosition / timeline.totalScroll : 0})`;
    syncLoadedMedia(frame.activeSegmentIndex);
    animationFrame = 0;
  }

  function updateCopy(scrollPosition) {
    config.sections.forEach((section, sectionIndex) => {
      const segment = timeline.segments[timeline.sectionSegmentIndexes[sectionIndex]];
      const local = clamp((scrollPosition - segment.start) / segment.weight);
      const isBefore = scrollPosition < segment.start;
      const isAfter = scrollPosition > segment.end;
      let opacity = 0;
      if (sectionIndex === 0) opacity = isAfter ? 0 : smoothstep(1 - local / 0.68);
      else if (sectionIndex === config.sections.length - 1) opacity = isBefore ? 0 : smoothstep(local / 0.38);
      else if (!isBefore && !isAfter) opacity = smoothstep(1 - Math.abs(local - 0.5) / 0.5);

      const copy = copyStates[sectionIndex];
      copy.style.opacity = String(opacity);
      const shift = reduceMotionQuery.matches ? 0 : (0.5 - local) * 2.5;
      copy.style.setProperty('--smw-copy-shift', `${shift}rem`);
      copy.style.pointerEvents = opacity > 0.55 ? 'auto' : 'none';
      const hidden = opacity <= 0.55;
      copy.inert = hidden;
      copy.setAttribute('aria-hidden', hidden ? 'true' : 'false');
    });
  }

  function updateNavigation(frame, scrollPosition) {
    const segment = timeline.segments[frame.activeSegmentIndex];
    const connectorProgress = segment.kind === 'connector'
      ? clamp((scrollPosition - segment.start) / segment.weight)
      : 0;
    const sectionIndex = segment.kind === 'connector' && connectorProgress >= 0.5
      ? Math.min(config.sections.length - 1, segment.sectionIndex + 1)
      : segment.sectionIndex;
    navButtons.forEach((button, index) => {
      const active = index === sectionIndex;
      button.classList.toggle('smw-nav__item--active', active);
      if (active) button.setAttribute('aria-current', 'step');
      else button.removeAttribute('aria-current');
    });
  }

  function scheduleRender() {
    if (!animationFrame && !destroyed) animationFrame = win.requestAnimationFrame(render);
  }

  function syncLoadedMedia(activeIndex) {
    if (reduceMotionQuery.matches) {
      sceneStates.forEach(releaseMedia);
      return;
    }
    sceneStates.forEach((state, index) => {
      const distance = Math.abs(index - activeIndex);
      if (distance <= preloadRadius) ensureMedia(state);
      else if (distance > retainRadius) releaseMedia(state);
    });
  }

  function ensureMedia(state) {
    const source = selectMediaSource(state.segment.media, preferMobile());
    updatePoster(state.still, source.still);
    if (!source.clip || state.sourceKey === source.clip || state.failedSources.has(source.clip)) return;
    releaseMedia(state);
    const fallback = source.variant === 'mobile' && state.segment.media.clip
      ? { clip: state.segment.media.clip, still: state.segment.media.still }
      : null;
    loadMedia(state, source.clip, fallback);
  }

  function loadMedia(state, clip, fallback = null) {
    state.sourceKey = clip;
    state.fetchController = new AbortController();
    win.fetch(clip, { signal: state.fetchController.signal })
      .then(response => {
        if (!response.ok) throw new Error(`Unable to load ${clip}: HTTP ${response.status}`);
        return response.blob();
      })
      .then(blob => {
        if (destroyed || state.sourceKey !== clip) return;
        state.objectUrl = win.URL.createObjectURL(blob);
        const video = element(doc, 'video', 'smw-scene__video');
        video.muted = true;
        video.playsInline = true;
        video.preload = 'auto';
        video.setAttribute('muted', '');
        video.setAttribute('playsinline', '');
        video.src = state.objectUrl;
        video.addEventListener('loadedmetadata', () => {
          state.ready = true;
          seekToTarget(state, true);
        });
        video.addEventListener('loadeddata', () => {
          if (!preferMobile()) markPainted(state);
          if (userReady) primeVideo(state);
        });
        video.addEventListener('seeked', () => {
          markPainted(state);
          seekToTarget(state);
        });
        state.video = video;
        state.element.append(video);
      })
      .catch(error => {
        if (error?.name === 'AbortError' || destroyed || state.sourceKey !== clip) return;
        state.failedSources.add(clip);
        releaseMedia(state);
        if (fallback?.clip && fallback.clip !== clip && !state.failedSources.has(fallback.clip)) {
          updatePoster(state.still, fallback.still);
          loadMedia(state, fallback.clip);
        }
      });
  }

  function seekToTarget(state, force = false) {
    const video = state.video;
    if (!state.ready || !video || video.seeking || !Number.isFinite(video.duration)) return;
    const lastFrameTime = Math.max(0, video.duration - endFrameGuard);
    const requested = state.targetProgress >= 1
      ? lastFrameTime
      : Math.min(lastFrameTime, state.targetProgress * video.duration);
    const epsilon = preferMobile() ? 0.02 : 0.006;
    if (force || Math.abs(video.currentTime - requested) > epsilon) {
      try {
        video.currentTime = requested;
      } catch {
        // Metadata races are retried by the next render or seeked event.
      }
    }
  }

  function markPainted(state) {
    if (state.painted) return;
    state.painted = true;
    state.element.classList.add('smw-scene--painted');
  }

  function primeVideo(state) {
    const video = state.video;
    if (!video || !preferMobile()) return;
    try {
      const pending = video.play();
      if (pending?.then) {
        pending.then(() => {
          video.pause();
          markPainted(state);
          seekToTarget(state, true);
        }).catch(() => {});
      }
    } catch {
      // The poster remains visible if the browser rejects priming.
    }
  }

  function releaseMedia(state) {
    state.fetchController?.abort();
    state.fetchController = null;
    if (state.video) {
      state.video.pause();
      state.video.removeAttribute('src');
      state.video.load();
      state.video.remove();
    }
    if (state.objectUrl) win.URL.revokeObjectURL(state.objectUrl);
    state.video = null;
    state.objectUrl = null;
    state.sourceKey = null;
    state.ready = false;
    state.painted = false;
    state.element.classList.remove('smw-scene--painted');
  }

  function refreshResponsiveMedia() {
    sceneStates.forEach(state => {
      const source = selectMediaSource(state.segment.media, preferMobile());
      updatePoster(state.still, source.still);
      if (state.sourceKey && state.sourceKey !== source.clip) releaseMedia(state);
      state.failedSources.clear();
    });
    layout();
  }

  function jumpToSection(sectionIndex) {
    const segmentIndex = timeline.sectionSegmentIndexes[sectionIndex];
    const segment = timeline.segments[segmentIndex];
    win.scrollTo({
      top: rootStart + segment.start * viewportHeight,
      behavior: reduceMotionQuery.matches ? 'auto' : 'smooth',
    });
  }

  function onFirstGesture() {
    if (userReady) return;
    userReady = true;
    sceneStates.forEach(primeVideo);
  }

  function onResize() {
    if (coarsePointerQuery.matches && win.innerWidth === layoutWidth) return;
    layout();
  }

  function destroy() {
    if (destroyed) return;
    destroyed = true;
    life.abort();
    if (animationFrame) win.cancelAnimationFrame(animationFrame);
    removeMediaQueryListener(smallViewportQuery, refreshResponsiveMedia);
    removeMediaQueryListener(coarsePointerQuery, refreshResponsiveMedia);
    removeMediaQueryListener(reduceMotionQuery, refreshResponsiveMedia);
    sceneStates.forEach(releaseMedia);
    root.remove();
  }

  win.addEventListener('scroll', scheduleRender, { passive: true, signal: life.signal });
  win.addEventListener('resize', onResize, { passive: true, signal: life.signal });
  win.addEventListener('orientationchange', layout, { passive: true, signal: life.signal });
  win.addEventListener('pointerdown', onFirstGesture, { once: true, passive: true, signal: life.signal });
  win.addEventListener('touchstart', onFirstGesture, { once: true, passive: true, signal: life.signal });
  addMediaQueryListener(smallViewportQuery, refreshResponsiveMedia);
  addMediaQueryListener(coarsePointerQuery, refreshResponsiveMedia);
  addMediaQueryListener(reduceMotionQuery, refreshResponsiveMedia);

  layout();

  return {
    destroy,
    refresh: layout,
    jumpTo: jumpToSection,
    get activeSegmentIndex() {
      return currentSegmentIndex;
    },
  };
}

function buildHeader(doc, config, jumpToSection) {
  const header = element(doc, 'header', 'smw-header');
  const navButtons = [];
  if (config.brand) {
    const brand = element(doc, 'a', 'smw-brand');
    brand.href = safeHref(config.brand.href || '#');
    brand.textContent = config.brand.name || '';
    header.append(brand);
  }

  if (config.nav !== false) {
    const nav = element(doc, 'nav', 'smw-nav');
    nav.setAttribute('aria-label', 'Journey sections');
    config.sections.forEach((section, index) => {
      const button = element(doc, 'button', 'smw-nav__item');
      button.type = 'button';
      button.textContent = section.label || section.title || section.id;
      button.addEventListener('click', () => jumpToSection(index));
      nav.append(button);
      navButtons.push(button);
    });
    header.append(nav);
  }

  return { element: header, navButtons };
}

function buildTags(doc, tags) {
  const list = element(doc, 'ul', 'smw-copy__tags');
  for (const tag of tags) appendText(doc, list, 'li', '', tag);
  return list;
}

function buildActions(doc, cta) {
  const actions = element(doc, 'div', 'smw-copy__actions');
  if (cta.primary) actions.append(actionLink(doc, cta.primary, 'smw-button smw-button--primary'));
  if (cta.secondary) actions.append(actionLink(doc, cta.secondary, 'smw-button smw-button--secondary'));
  return actions;
}

function actionLink(doc, action, className) {
  const link = element(doc, 'a', className);
  link.href = safeHref(action.href || '#');
  link.textContent = action.label || 'Continue';
  return link;
}

function safeHref(value) {
  const href = String(value).trim();
  return /^(?:https?:|mailto:|tel:|#|\/(?!\/))/i.test(href) ? href : '#';
}

function appendText(doc, parent, tag, className, value) {
  const child = element(doc, tag, className);
  child.textContent = String(value);
  parent.append(child);
  return child;
}

function updatePoster(image, source) {
  if (source && image.getAttribute('src') !== source) image.src = source;
}

function element(doc, tag, className) {
  const node = doc.createElement(tag);
  if (className) node.className = className;
  return node;
}

function positiveNumber(value, label) {
  const number = Number(value);
  if (!Number.isFinite(number) || number <= 0) throw new TypeError(`${label} must be a positive number.`);
  return number;
}

function nonNegativeInteger(value, fallback) {
  if (value == null) return fallback;
  const number = Number(value);
  if (!Number.isInteger(number) || number < 0) throw new TypeError('Media radii must be non-negative integers.');
  return number;
}

function addMediaQueryListener(query, listener) {
  if (query.addEventListener) query.addEventListener('change', listener);
  else query.addListener(listener);
}

function removeMediaQueryListener(query, listener) {
  if (query.removeEventListener) query.removeEventListener('change', listener);
  else query.removeListener(listener);
}
