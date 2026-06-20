/** Types for the forward-looking section. */

export interface ForecastPoint {
  year: number;
  forecast: number;
  lower: number;
  upper: number;
}

export interface Forecast {
  history: Record<string, number>;
  forecast: ForecastPoint[];
  n: number;
  method: string;
}

export interface Benchmark {
  key: string;
  label: string;
  cagr: number;
  source: string;
  kind: 'internal' | 'external';
}

export interface Recompete {
  award_id: string;
  recipient: string | null;
  amount: number;
  agency: string | null;
  naics: string | null;
  end_date: string;
  incumbent_entrenchment: number | null;
}

export interface ForwardData {
  forecast: Forecast;
  benchmarks: Benchmark[];
  recompete: Recompete[];
  recompete_total: number;
  as_of: string;
  window_months: number;
}

/** "entrenched" | "contested" | "open" from a market's top-1 vendor share. */
export function entrenchmentLabel(share: number | null): { label: string; color: string } {
  if (share === null) return { label: '—', color: '#666666' };
  if (share >= 0.25) return { label: 'entrenched', color: '#ef4444' };
  if (share >= 0.1) return { label: 'contested', color: '#eab308' };
  return { label: 'open', color: '#22c55e' };
}
