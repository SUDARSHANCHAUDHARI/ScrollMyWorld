import { mountScrollMyWorld } from '../runtime/scroll-my-world.js';

const generated = './generated';

mountScrollMyWorld(document.getElementById('journey'), {
  ariaLabel: 'From signal to shared experience',
  brand: { name: 'Synthetic Worlds', href: '#journey' },
  crossfade: 0.08,
  diveScroll: 1.25,
  connectorScroll: 0.65,
  frameRate: 24,
  sections: [
    {
      id: 'origin',
      label: 'Signal',
      eyebrow: '01 — The signal',
      title: 'Every world starts small.',
      body: 'A deterministic frame chain proves the experience before a single generation credit is spent.',
      tags: ['No credits', 'Frame locked'],
      accent: '#df5c3d',
      clip: `${generated}/origin.mp4`,
      clipMobile: `${generated}/origin-mobile.mp4`,
      still: `${generated}/origin.png`,
      stillMobile: `${generated}/origin-mobile.png`,
      scroll: 1.55,
      linger: 0.35,
    },
    {
      id: 'craft',
      label: 'Craft',
      eyebrow: '02 — The craft',
      title: 'Motion carries the story.',
      body: 'Each clip hands its decoded terminal frame to the next clip without reversing the camera contract.',
      tags: ['Bounded memory', 'Responsive media'],
      accent: '#39826a',
      clip: `${generated}/craft.mp4`,
      clipMobile: `${generated}/craft-mobile.mp4`,
      still: `${generated}/craft.png`,
      stillMobile: `${generated}/craft-mobile.png`,
    },
    {
      id: 'finale',
      label: 'Share',
      eyebrow: '03 — The payoff',
      title: 'Then the world is yours.',
      body: 'Replace these synthetic clips with generated films while keeping the same tested runtime contract.',
      accent: '#b5415b',
      clip: `${generated}/finale.mp4`,
      clipMobile: `${generated}/finale-mobile.mp4`,
      still: `${generated}/finale.png`,
      stillMobile: `${generated}/finale-mobile.png`,
      scroll: 1.5,
      linger: 0.4,
      cta: {
        primary: { label: 'Replay the journey', href: '#journey' },
        secondary: { label: 'Read the skill', href: '../../SKILL.md' },
      },
    },
  ],
  connectors: [
    `${generated}/connector-1.mp4`,
    `${generated}/connector-2.mp4`,
  ],
  connectorsMobile: [
    `${generated}/connector-1-mobile.mp4`,
    `${generated}/connector-2-mobile.mp4`,
  ],
});
