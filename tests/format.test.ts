import { describe, expect, it } from 'vitest';
import {
  formatMetric,
  formatPct,
  formatPerCapita,
  formatSignedPct,
  formatUSD,
} from '../src/lib/format';
import { METRICS } from '../src/domain/geo';

describe('formatUSD', () => {
  it('scales to T/B/M/K', () => {
    expect(formatUSD(3.28e12)).toBe('$3.28T');
    expect(formatUSD(4.5e9)).toBe('$4.5B');
    expect(formatUSD(2.3e6)).toBe('$2.3M');
    expect(formatUSD(5000)).toBe('$5K');
    expect(formatUSD(42)).toBe('$42');
  });
});

describe('formatPct', () => {
  it('renders a fraction as a percent', () => {
    expect(formatPct(0.309)).toBe('30.9%');
  });
});

describe('formatSignedPct', () => {
  it('adds a + for positive, - stays', () => {
    expect(formatSignedPct(0.123)).toBe('+12.3%');
    expect(formatSignedPct(-0.04)).toBe('-4.0%');
    expect(formatSignedPct(0)).toBe('0.0%');
  });
});

describe('formatPerCapita', () => {
  it('rounds and groups thousands', () => {
    expect(formatPerCapita(52371.4)).toBe('$52,371');
  });
});

describe('formatMetric', () => {
  it('uses the metric kind', () => {
    const pc = METRICS.find((m) => m.key === 'per_capita')!;
    const total = METRICS.find((m) => m.key === 'total')!;
    const cagr = METRICS.find((m) => m.key === 'cagr')!;
    const intensity = METRICS.find((m) => m.key === 'contract_intensity')!;
    expect(formatMetric(52371, pc)).toBe('$52,371/capita');
    expect(formatMetric(4.5e9, total)).toBe('$4.5B');
    expect(formatMetric(0.123, cagr)).toBe('+12.3%');
    expect(formatMetric(0.34, intensity)).toBe('34.0%');
  });
});
