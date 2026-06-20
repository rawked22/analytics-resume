import { describe, expect, it } from 'vitest';
import {
  METRICS,
  captureColor,
  colorFor,
  divergingColor,
  metricDomain,
  metricValue,
  rampColor,
  years,
  type GeoRow,
  type MetricDef,
} from '../src/domain/geo';

const row = (over: Partial<GeoRow> = {}): GeoRow => ({
  state: 'VA',
  name: 'Virginia',
  by_year: { '2023': 100, '2024': 150 },
  total: 250,
  population: 8_000_000,
  per_capita: 31.25,
  rank: 1,
  national_share: 0.3,
  yoy_latest: 0.5,
  cagr: 0.1,
  share_shift_pp: 2.5,
  state_wages: 1000,
  state_employment: 100,
  avg_annual_pay: 70000,
  contract_intensity: 0.34,
  contract_per_worker: 26000,
  ...over,
});

const metricBy = (k: string): MetricDef => METRICS.find((m) => m.key === k)!;

describe('metricValue', () => {
  it('reads the right field per metric', () => {
    const r = row();
    expect(metricValue(r, 'total')).toBe(250);
    expect(metricValue(r, 'per_capita')).toBe(31.25);
    expect(metricValue(r, 'cagr')).toBe(0.1);
    expect(metricValue(r, 'yoy_latest')).toBe(0.5);
    expect(metricValue(r, 'contract_intensity')).toBe(0.34);
  });
});

describe('METRICS', () => {
  it('includes a sequential contract-intensity (BLS framing) metric', () => {
    const m = METRICS.find((x) => x.key === 'contract_intensity');
    expect(m).toBeDefined();
    expect(m!.kind).toBe('pct');
    expect(m!.scale).toBe('sequential');
  });
});

describe('metricDomain', () => {
  it('uses max for sequential metrics', () => {
    const rows = [row({ total: 10 }), row({ total: 80 }), row({ total: 30 })];
    expect(metricDomain(rows, metricBy('total'))).toBe(80);
  });
  it('uses max-abs for diverging metrics (negatives count)', () => {
    const rows = [row({ cagr: 0.1 }), row({ cagr: -0.4 }), row({ cagr: 0.2 })];
    expect(metricDomain(rows, metricBy('cagr'))).toBeCloseTo(0.4);
  });
});

describe('years', () => {
  it('returns sorted numeric years', () => {
    expect(years(row({ by_year: { '2024': 1, '2020': 1, '2022': 1 } }))).toEqual([2020, 2022, 2024]);
  });
});

describe('rampColor (sequential)', () => {
  it('t=0 -> cold base, t>=1 -> hot', () => {
    expect(rampColor(0, '#22c55e')).toBe('#04140b');
    expect(rampColor(5, '#22c55e')).toBe('#22c55e');
  });
});

describe('divergingColor', () => {
  it('0 -> neutral, +1 -> hot, -1 -> red', () => {
    expect(divergingColor(0, '#22c55e')).toBe('#0c0c0c');
    expect(divergingColor(1, '#22c55e')).toBe('#22c55e');
    expect(divergingColor(-1, '#22c55e')).toBe('#ef4444');
  });
  it('clamps out-of-range input', () => {
    expect(divergingColor(-5, '#22c55e')).toBe('#ef4444');
  });
});

describe('captureColor', () => {
  it('maps capture levels red (monopolized) -> green (competitive)', () => {
    expect(captureColor('monopolized')).toBe('#ef4444');
    expect(captureColor('dominated')).toBe('#f59e0b');
    expect(captureColor('concentrated')).toBe('#eab308');
    expect(captureColor('competitive')).toBe('#22c55e');
  });
});

describe('colorFor', () => {
  it('sequential: base color when domain is 0', () => {
    expect(colorFor(row(), metricBy('total'), 0)).toBe('#04140b');
  });
  it('diverging: neutral when domain is 0', () => {
    expect(colorFor(row(), metricBy('cagr'), 0)).toBe('#0c0c0c');
  });
  it('diverging: negative cagr trends red', () => {
    const c = colorFor(row({ cagr: -0.4 }), metricBy('cagr'), 0.4);
    expect(c).toBe('#ef4444');
  });
});
