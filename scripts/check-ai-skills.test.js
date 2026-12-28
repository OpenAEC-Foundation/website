'use strict';
const { test } = require('node:test');
const assert = require('node:assert/strict');
const fs = require('fs');
const path = require('path');
const { spawnSync } = require('child_process');
const ROOT = path.join(__dirname, '..');
const { skills, groepen } = require('../content/ai-skills.js');
const F = require('./functies-overzicht');
const local = (u) => path.join(ROOT, u.replace('https://open-aec.com', ''));

test('de skills zijn gelijk met de wiki', () => {
  const r = spawnSync(process.execPath, [path.join(__dirname, 'build-ai-skills.js'), '--check'], { encoding: 'utf8' });
  assert.equal(r.status, 0, r.stderr || r.stdout);
});

test('elke skill is compleet in twee talen en verwijst naar bestaande functies en onderwerpen', () => {
  assert.equal(new Set(skills.map((s) => s.id)).size, skills.length, 'dubbele id');
  for (const s of skills) {
    assert.match(s.id, /^[a-z0-9]+(-[a-z0-9]+)*$/);
    assert.ok(groepen.some((g) => g.id === s.groep), `${s.id}: onbekende groep`);
    for (const x of [s.t, s.d, s.als, s.vraag, ...s.nodig, ...s.stappen, ...s.uit, ...s.let]) assert.ok(x.length === 2 && x[0] && x[1], `${s.id}: tekst mist een taal`);
    assert.ok(s.als.every((x) => x.length <= 1024), `${s.id}: omschrijving te lang voor SKILL.md`);
    assert.ok(s.kennis.length && s.stappen.length >= 3, `${s.id}: kennis of stappen missen`);
    s.rollen.forEach(F.functie);
    s.onderwerpen.forEach(F.onderwerp);
  }
});

test('elk adres in api/skills.json bestaat en de versie klopt met SKILL.md', () => {
  const api = JSON.parse(fs.readFileSync(path.join(ROOT, 'api/skills.json'), 'utf8')).skills;
  assert.equal(api.length, skills.length * 2);
  for (const s of api) {
    for (const u of [s.skill, s.download, s.single_file, ...s.sources.map((x) => x.file)]) assert.ok(fs.existsSync(local(u)), `ontbreekt: ${u}`);
    const md = fs.readFileSync(local(s.skill), 'utf8');
    assert.ok(md.startsWith(`---\nname: ${s.id}\n`) || md.startsWith(`---\r\nname: ${s.id}\r\n`), `${s.id}: kop van SKILL.md`);
    assert.ok(md.includes(`version: "${s.version}"`), `${s.id}: versie`);
    for (const m of md.matchAll(/\]\((references\/[^)]+)\)/g)) assert.ok(fs.existsSync(path.join(path.dirname(local(s.skill)), m[1])), `${s.id}: ${m[1]}`);
  }
});
