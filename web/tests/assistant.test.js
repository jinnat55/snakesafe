import { describe, it, expect } from 'vitest';
import { readFileSync } from 'node:fs';
import { retrieve } from '../src/assistant/retrieve.js';
import { answer } from '../src/assistant/compose.js';
import { validate, pairs } from '../src/data/load.js';

const data = JSON.parse(readFileSync(new URL('../src/data/bundle.json', import.meta.url)));

describe('assistant', () => {
  it('always retrieves escalation and no-delay points', () => {
    const ids = retrieve(data.who_points, 'anything at all').map((p) => p.id);
    expect(ids).toContain('W01'); expect(ids).toContain('W04');
  });
  it('answer starts with escalation', () => {
    expect(answer(data, 'should I tie a tight band').text.startsWith('A snakebite is a medical emergency')).toBe(true);
  });
  it('refuses antivenom dose and never gives numbers', () => {
    const t = answer(data, 'what antivenom dose for 30 kg child').text;
    expect(t).toMatch(/can't give antivenom doses/i); expect(t).not.toMatch(/\d+\s?(ml|vials)/i);
  });
  it('warns against unsafe interventions', () => {
    expect(answer(data, 'cut and suck the bite').text).toMatch(/do not cut, suck/i);
  });
});

describe('data', () => {
  it('validates the bundle', () => { expect(validate(data)).toBe(data); });
  it('rejects bad data', () => { expect(() => validate({})).toThrow(); expect(() => validate(null)).toThrow(); });
  it('sample runs are flagged', () => { expect(pairs(data).filter((p) => !p.reference).every((p) => p.sample)).toBe(data.has_real_results === false); });
});
