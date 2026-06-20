/** Display formatting helpers (pure). */
import type { MetricDef } from '../domain/geo';

export function formatUSD(n: number): string {
  if (n >= 1e12) return `$${(n / 1e12).toFixed(2)}T`;
  if (n >= 1e9) return `$${(n / 1e9).toFixed(1)}B`;
  if (n >= 1e6) return `$${(n / 1e6).toFixed(1)}M`;
  if (n >= 1e3) return `$${(n / 1e3).toFixed(0)}K`;
  return `$${n.toFixed(0)}`;
}

export function formatPct(fraction: number): string {
  return `${(fraction * 100).toFixed(1)}%`;
}

/** Signed percent for growth/change metrics, e.g. +12.3% / -4.0%. */
export function formatSignedPct(fraction: number): string {
  const pct = fraction * 100;
  const sign = pct > 0 ? '+' : '';
  return `${sign}${pct.toFixed(1)}%`;
}

export function formatPerCapita(n: number): string {
  return `$${Math.round(n).toLocaleString('en-US')}`;
}

/** Format a value according to a metric's kind. */
export function formatMetric(value: number, metric: MetricDef): string {
  switch (metric.kind) {
    case 'usd':
      return formatUSD(value);
    case 'usd_pc':
      return `${formatPerCapita(value)}/capita`;
    case 'pct':
      return formatPct(value);
    case 'pct_signed':
      return formatSignedPct(value);
  }
}
