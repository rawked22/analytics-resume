/**
 * Pure geo/metric logic for the dashboard. No React, no fetch, no DOM.
 * Every value the map renders comes from here so it can be unit-tested.
 */

export interface GeoRow {
  state: string;
  name: string;
  by_year: Record<string, number>;
  total: number;
  population: number;
  per_capita: number;
  rank: number;
  national_share: number;
  yoy_latest: number;
  cagr: number;
  share_shift_pp: number;
  // BLS QCEW framing (0 when no BLS coverage, e.g. territories)
  state_wages: number;
  state_employment: number;
  avg_annual_pay: number;
  contract_intensity: number; // framing-year contract $ / total state wages
  contract_per_worker: number;
}

export interface Insight {
  id: string;
  kind: 'warning' | 'info' | 'opportunity';
  title: string;
  body: string;
}

export type CaptureLevel = 'monopolized' | 'dominated' | 'concentrated' | 'competitive';

export interface CapturedMarket {
  code: string;
  name: string;
  total: number;
  top1_vendor: string;
  top1_share: number;
  top3_share: number;
  capture: CaptureLevel;
  vendors: { name: string; share: number }[];
}

export interface DependenceOutlier {
  state: string;
  name: string;
  contract_intensity: number;
  z: number;
}

export interface Anomalies {
  captured_markets: CapturedMarket[];
  dependence_outliers: DependenceOutlier[];
}

/** Color for a market by how captured it is (red = monopolized -> green = open). */
export function captureColor(level: CaptureLevel): string {
  switch (level) {
    case 'monopolized':
      return '#ef4444';
    case 'dominated':
      return '#f59e0b';
    case 'concentrated':
      return '#eab308';
    case 'competitive':
      return '#22c55e';
  }
}

export interface NationalSummary {
  fiscal_years: number[];
  by_year: Record<string, number>;
  yoy: Record<string, number>;
  total: number;
  national_cagr: number;
  real_cagr: number | null;
  latest_yoy: number;
  n_active_states: number;
  hhi: number;
  top5_share: number;
  risers: Mover[];
  decliners: Mover[];
}

export interface Mover {
  state: string;
  name: string;
  cagr: number;
  total: number;
}

export interface Envelope<T> {
  meta: {
    source: string;
    fiscal_years: number[];
    per_capita_note: string;
  };
  results: T[];
}

export type MetricKey = 'per_capita' | 'total' | 'contract_intensity' | 'cagr' | 'yoy_latest';
export type Scale = 'sequential' | 'diverging';
export type Kind = 'usd' | 'usd_pc' | 'pct' | 'pct_signed';

export interface MetricDef {
  key: MetricKey;
  label: string;
  kind: Kind;
  scale: Scale;
  hot: string;
}

export const METRICS: MetricDef[] = [
  { key: 'contract_intensity', label: 'Contracts ÷ state wages', kind: 'pct', scale: 'sequential', hot: '#14b8a6' },
  { key: 'per_capita', label: 'Per-capita $', kind: 'usd_pc', scale: 'sequential', hot: '#22c55e' },
  { key: 'total', label: 'Total $', kind: 'usd', scale: 'sequential', hot: '#4ade80' },
  { key: 'cagr', label: '5-yr growth (CAGR)', kind: 'pct_signed', scale: 'diverging', hot: '#22c55e' },
  { key: 'yoy_latest', label: 'Latest YoY', kind: 'pct_signed', scale: 'diverging', hot: '#22c55e' },
];

export function metricValue(row: GeoRow, metric: MetricKey): number {
  return row[metric];
}

export function years(row: GeoRow): number[] {
  return Object.keys(row.by_year).map(Number).sort((a, b) => a - b);
}

/** Domain used to normalize colors: max for sequential, max-abs for diverging. */
export function metricDomain(rows: GeoRow[], metric: MetricDef): number {
  return rows.reduce((m, r) => {
    const v = metricValue(r, metric.key);
    return Math.max(m, metric.scale === 'diverging' ? Math.abs(v) : v);
  }, 0);
}

function hexToRgb(hex: string): [number, number, number] {
  const h = hex.replace('#', '');
  return [parseInt(h.slice(0, 2), 16), parseInt(h.slice(2, 4), 16), parseInt(h.slice(4, 6), 16)];
}

function rgbToHex(r: number, g: number, b: number): string {
  const to = (n: number) => Math.round(n).toString(16).padStart(2, '0');
  return `#${to(r)}${to(g)}${to(b)}`;
}

function lerp(from: string, to: string, t: number): string {
  const [r1, g1, b1] = hexToRgb(from);
  const [r2, g2, b2] = hexToRgb(to);
  return rgbToHex(r1 + (r2 - r1) * t, g1 + (g2 - g1) * t, b1 + (b2 - b1) * t);
}

const COLD = '#04140b'; // near-black green base for empty/low (sequential)
const NEUTRAL = '#0c0c0c'; // near-black neutral for zero (diverging)
const NEG = '#ef4444'; // decline (diverging)

/** Sequential ramp COLD -> hot, sqrt-eased so the long tail stays visible. */
export function rampColor(t: number, hot: string): string {
  const eased = Math.sqrt(Math.max(0, Math.min(1, t)));
  return lerp(COLD, hot, eased);
}

/** Diverging ramp: negative -> red, 0 -> neutral, positive -> hot (green). */
export function divergingColor(t: number, hot: string): string {
  const c = Math.max(-1, Math.min(1, t));
  if (c >= 0) return lerp(NEUTRAL, hot, Math.sqrt(c));
  return lerp(NEUTRAL, NEG, Math.sqrt(-c));
}

export function colorFor(row: GeoRow, metric: MetricDef, domain: number): string {
  if (domain <= 0) return metric.scale === 'diverging' ? NEUTRAL : COLD;
  const v = metricValue(row, metric.key);
  return metric.scale === 'diverging'
    ? divergingColor(v / domain, metric.hot)
    : rampColor(v / domain, metric.hot);
}
