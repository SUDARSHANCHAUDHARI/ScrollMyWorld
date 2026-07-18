import assert from 'node:assert/strict';
import test from 'node:test';

import { Window } from 'happy-dom';

import { mountScrollMyWorld } from '../scroll-my-world/skills/scroll-my-world/assets/runtime/scroll-my-world.js';

const config = {
  brand: { name: 'Test World', href: '#journey' },
  preloadRadius: 0,
  retainRadius: 0,
  sections: [
    {
      id: 'origin',
      label: 'Origin',
      title: 'Origin',
      clip: '/origin.mp4',
      clipMobile: '/origin-mobile.mp4',
      still: '/origin.jpg',
      stillMobile: '/origin-mobile.jpg',
    },
    {
      id: 'finale',
      label: 'Finale',
      title: 'Finale',
      clip: '/finale.mp4',
      clipMobile: '/finale-mobile.mp4',
      still: '/finale.jpg',
      stillMobile: '/finale-mobile.jpg',
    },
  ],
};

test('reduced motion renders posters without fetching video', () => {
  const harness = createHarness({ reducedMotion: true });
  const controller = mountScrollMyWorld(harness.container, config);

  assert.equal(harness.fetchCalls.length, 0);
  assert.equal(harness.container.querySelectorAll('video').length, 0);
  assert.equal(harness.container.querySelector('img')?.getAttribute('src'), '/origin.jpg');

  controller.destroy();
  harness.close();
});

test('destroy revokes Blob URLs, removes the root, and stops scroll work', async () => {
  const harness = createHarness();
  const controller = mountScrollMyWorld(harness.container, config);
  await harness.flushAsync();

  assert.deepEqual(harness.fetchCalls, ['/origin.mp4']);
  assert.equal(harness.createdUrls.length, 1);

  const scheduledBeforeDestroy = harness.animationFrameRequests;
  controller.destroy();
  harness.window.dispatchEvent(new harness.window.Event('scroll'));

  assert.deepEqual(harness.revokedUrls, harness.createdUrls);
  assert.equal(harness.container.children.length, 0);
  assert.equal(harness.animationFrameRequests, scheduledBeforeDestroy);
  harness.close();
});

test('responsive media changes replace desktop clips with mobile clips', async () => {
  const harness = createHarness();
  const controller = mountScrollMyWorld(harness.container, config);
  await harness.flushAsync();

  harness.mediaQueries.get('(max-width: 860px)').setMatches(true);
  await harness.flushAsync();

  assert.deepEqual(harness.fetchCalls, ['/origin.mp4', '/origin-mobile.mp4']);
  assert.ok(harness.revokedUrls.includes(harness.createdUrls[0]));
  assert.equal(harness.container.querySelector('img')?.getAttribute('src'), '/origin-mobile.jpg');

  controller.destroy();
  harness.close();
});

test('native section buttons drive accessible journey navigation', () => {
  const harness = createHarness();
  const controller = mountScrollMyWorld(harness.container, config);
  const buttons = [...harness.container.querySelectorAll('button')];

  assert.deepEqual(buttons.map(button => button.type), ['button', 'button']);
  assert.equal(buttons[0].closest('nav')?.getAttribute('aria-label'), 'Journey sections');
  buttons[1].click();
  assert.equal(harness.scrollCalls.at(-1)?.behavior, 'smooth');
  assert.ok(harness.scrollCalls.at(-1)?.top > 0);

  controller.destroy();
  harness.close();
});

function createHarness({ reducedMotion = false } = {}) {
  const window = new Window({ url: 'https://example.test/' });
  const document = window.document;
  const container = document.createElement('div');
  container.id = 'journey';
  document.body.append(container);

  Object.defineProperty(window, 'innerHeight', { configurable: true, value: 800 });
  Object.defineProperty(window, 'innerWidth', { configurable: true, value: 1200 });
  Object.defineProperty(window, 'scrollY', { configurable: true, value: 0, writable: true });

  const mediaQueries = new Map();
  window.matchMedia = query => {
    if (!mediaQueries.has(query)) {
      mediaQueries.set(
        query,
        new TestMediaQueryList(window, query, (
          query === '(prefers-reduced-motion: reduce)' && reducedMotion
        )),
      );
    }
    return mediaQueries.get(query);
  };

  const fetchCalls = [];
  window.fetch = async source => {
    fetchCalls.push(String(source));
    return {
      ok: true,
      blob: async () => new window.Blob([String(source)], { type: 'video/mp4' }),
    };
  };

  const createdUrls = [];
  const revokedUrls = [];
  window.URL.createObjectURL = () => {
    const url = `blob:test-${createdUrls.length + 1}`;
    createdUrls.push(url);
    return url;
  };
  window.URL.revokeObjectURL = url => revokedUrls.push(url);

  window.HTMLMediaElement.prototype.play = async () => {};
  window.HTMLMediaElement.prototype.pause = () => {};
  window.HTMLMediaElement.prototype.load = () => {};

  let animationFrameRequests = 0;
  let nextAnimationFrame = 1;
  const animationFrames = new Map();
  window.requestAnimationFrame = callback => {
    const id = nextAnimationFrame;
    nextAnimationFrame += 1;
    animationFrameRequests += 1;
    animationFrames.set(id, callback);
    return id;
  };
  window.cancelAnimationFrame = id => animationFrames.delete(id);

  const scrollCalls = [];
  window.scrollTo = options => {
    scrollCalls.push(options);
    window.scrollY = options.top;
  };

  return {
    window,
    container,
    mediaQueries,
    fetchCalls,
    createdUrls,
    revokedUrls,
    scrollCalls,
    get animationFrameRequests() {
      return animationFrameRequests;
    },
    async flushAsync() {
      await Promise.resolve();
      await Promise.resolve();
      await Promise.resolve();
    },
    close() {
      window.happyDOM.close();
    },
  };
}

class TestMediaQueryList {
  constructor(window, media, matches) {
    this.window = window;
    this.media = media;
    this.matches = matches;
    this.listeners = new Set();
    this.legacyListeners = new Set();
  }

  setMatches(matches) {
    this.matches = matches;
    const event = new this.window.Event('change');
    this.listeners.forEach(listener => listener(event));
    this.legacyListeners.forEach(listener => listener(event));
  }

  addEventListener(type, listener) {
    if (type === 'change') this.listeners.add(listener);
  }

  removeEventListener(type, listener) {
    if (type === 'change') this.listeners.delete(listener);
  }

  addListener(listener) {
    this.legacyListeners.add(listener);
  }

  removeListener(listener) {
    this.legacyListeners.delete(listener);
  }
}
