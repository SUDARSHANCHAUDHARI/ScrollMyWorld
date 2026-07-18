import assert from 'node:assert/strict';
import { access, readFile } from 'node:fs/promises';
import path from 'node:path';
import test from 'node:test';
import { fileURLToPath } from 'node:url';

const repoRoot = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const pluginRoot = path.join(repoRoot, 'scroll-my-world');

async function readJson(relativePath) {
  return JSON.parse(await readFile(path.join(repoRoot, relativePath), 'utf8'));
}

test('Claude marketplace exposes the nested cross-agent plugin', async () => {
  const marketplace = await readJson('.claude-plugin/marketplace.json');
  const plugin = marketplace.plugins.find(({ name }) => name === 'scroll-my-world');

  assert.equal(marketplace.name, 'scroll-my-world');
  assert.equal(plugin.source, './scroll-my-world');
  assert.deepEqual(plugin.skills, ['./skills/scroll-my-world']);
});

test('Claude and Codex manifests describe the same plugin version', async () => {
  const claude = await readJson('scroll-my-world/.claude-plugin/plugin.json');
  const codex = await readJson('scroll-my-world/.codex-plugin/plugin.json');
  const workspace = await readJson('package.json');

  assert.equal(claude.name, 'scroll-my-world');
  assert.equal(codex.name, claude.name);
  assert.equal(codex.version, claude.version);
  assert.equal(workspace.version, '0.3.0');
  assert.equal(claude.version, workspace.version);
});

test('portable skill contains the generation pipeline and runtime', async () => {
  const required = [
    'skills/scroll-my-world/SKILL.md',
    'skills/scroll-my-world/references/agent-compatibility.md',
    'skills/scroll-my-world/references/higgsfield-pipeline.md',
    'skills/scroll-my-world/scripts/check_environment.py',
    'skills/scroll-my-world/scripts/install_agent_skill.py',
    'skills/scroll-my-world/scripts/knockout.py',
    'skills/scroll-my-world/assets/runtime/scroll-my-world.js',
  ];

  await Promise.all(required.map((relativePath) => access(path.join(pluginRoot, relativePath))));
  await access(path.join(repoRoot, 'CHANGELOG.md'));
});

test('skill trigger stays concise enough for reliable routing', async () => {
  const skill = await readFile(
    path.join(pluginRoot, 'skills/scroll-my-world/SKILL.md'),
    'utf8',
  );
  const description = skill.match(/^description:\s*(.+)$/m)?.[1] ?? '';

  assert.ok(description.length >= 80);
  assert.ok(description.length <= 250);
  assert.match(description, /scroll/i);
  assert.match(description, /seam/i);
});

test('repository exposes a no-credit verification command', async () => {
  const packageJson = await readJson('package.json');

  assert.match(packageJson.scripts.verify, /test/);
  assert.match(packageJson.scripts.verify, /env:check/);
  assert.match(packageJson.scripts.verify, /demo:validate/);
});

test('README documents the complete project and author identity', async () => {
  const readme = await readFile(path.join(repoRoot, 'README.md'), 'utf8');

  for (const heading of [
    '## Supported AI agents and models',
    '## Credentials and security',
    '## Browser runtime',
    '## Development and verification',
    '## Release',
    '## Author and maintainer',
  ]) {
    assert.match(readme, new RegExp(`^${heading}$`, 'm'));
  }
  assert.match(readme, /Sudarshan Chaudhari/);
  assert.match(readme, /SudarshanTechLabs/);
  assert.match(readme, /SUDARSHANCHAUDHARI/);
  assert.match(readme, /sudarshantechlabs@gmail\.com/);
});

test('README local links resolve to repository files', async () => {
  const readme = await readFile(path.join(repoRoot, 'README.md'), 'utf8');
  const targets = [...readme.matchAll(/\[[^\]]+\]\(([^)]+)\)/g)]
    .map(match => match[1])
    .filter(target => !/^(?:https?:|mailto:|#)/.test(target))
    .map(target => decodeURIComponent(target.split('#', 1)[0]));

  await Promise.all(targets.map(target => access(path.resolve(repoRoot, target))));
});
