import { useState } from 'react';
import {
  captureColor,
  type Anomalies,
  type CapturedMarket,
  type CaptureLevel,
} from '../domain/geo';
import { formatPct, formatUSD } from '../lib/format';

const LEVELS: CaptureLevel[] = ['monopolized', 'dominated', 'concentrated', 'competitive'];

interface Props {
  anomalies: Anomalies;
  onSelectState: (state: string) => void;
}

function MarketRow({ m }: { m: CapturedMarket }): JSX.Element {
  const [open, setOpen] = useState(false);
  const color = captureColor(m.capture);
  return (
    <div className="border-b border-border last:border-0">
      <button
        onClick={() => setOpen((o) => !o)}
        className="w-full flex items-center gap-3 py-2 text-left hover:bg-surface/60 px-1"
      >
        <span className="w-44 shrink-0 text-xs text-text-primary truncate">{m.name}</span>
        <span className="flex-1 h-4 bg-surface rounded-sm overflow-hidden relative">
          <span className="h-full block" style={{ width: `${m.top1_share * 100}%`, backgroundColor: color }} />
        </span>
        <span className="w-12 shrink-0 text-right text-xs" style={{ color }}>
          {formatPct(m.top1_share)}
        </span>
        <span className="w-40 shrink-0 text-2xs text-text-secondary truncate hidden sm:block">
          {m.top1_vendor.replace(/,?\s+(INC|LLC|CORP|CORPORATION|CO)\.?$/i, '')}
        </span>
        <span className="w-12 shrink-0 text-right text-2xs text-text-muted">{formatUSD(m.total)}</span>
      </button>
      {open && (
        <div className="pl-2 pb-2 pr-2">
          <div className="text-2xs text-text-muted uppercase mb-1">Top vendors in this market</div>
          {m.vendors.map((v) => (
            <div key={v.name} className="flex items-center gap-2 text-2xs py-0.5">
              <span className="flex-1 truncate text-text-secondary">{v.name}</span>
              <span className="w-24 h-2 bg-surface rounded-sm overflow-hidden">
                <span className="h-full block bg-accent-teal" style={{ width: `${v.share * 100}%` }} />
              </span>
              <span className="w-10 text-right text-text-muted">{formatPct(v.share)}</span>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

/** The hero: which federal markets are captured by a single vendor. */
export function AnomalyRadar({ anomalies, onSelectState }: Props): JSX.Element {
  const markets = anomalies.captured_markets.slice(0, 12);
  const monopolized = anomalies.captured_markets.filter((m) => m.capture === 'monopolized').length;

  return (
    <section className="mb-6">
      <div className="flex flex-wrap items-baseline justify-between gap-2 mb-1">
        <h2 className="font-heading text-lg uppercase tracking-wider text-accent">
          &gt; anomaly radar // captured markets
        </h2>
        <div className="flex gap-3 text-2xs">
          {LEVELS.map((l) => (
            <span key={l} className="flex items-center gap-1 text-text-muted">
              <span className="w-2.5 h-2.5 rounded-sm" style={{ backgroundColor: captureColor(l) }} />
              {l}
            </span>
          ))}
        </div>
      </div>
      <p className="text-text-secondary text-xs mb-3">
        Each bar is a federal industry; the bar shows how much of it one vendor controls.{' '}
        <span className="text-error">{monopolized} market</span> is effectively monopolized (top
        vendor &gt; 50%). Click a row for the vendor breakdown.
      </p>

      <div className="terminal-card p-3 mb-4">
        {markets.map((m) => <MarketRow key={m.code} m={m} />)}
      </div>

      {anomalies.dependence_outliers.length > 0 && (
        <div className="terminal-card p-4">
          <div className="text-text-muted text-2xs uppercase tracking-wide mb-2">
            Dependence outliers &middot; states unusually reliant on federal contracts (z-score)
          </div>
          <div className="flex flex-wrap gap-2">
            {anomalies.dependence_outliers.map((o) => (
              <button
                key={o.state}
                onClick={() => onSelectState(o.state)}
                className="flex items-center gap-2 px-3 py-1.5 border border-border rounded-sm text-xs hover:border-warning"
              >
                <span className="text-text-primary">{o.name}</span>
                <span className="text-warning">{formatPct(o.contract_intensity)} of wages</span>
                <span className="text-text-muted text-2xs">{o.z.toFixed(1)}σ</span>
              </button>
            ))}
          </div>
        </div>
      )}
    </section>
  );
}
