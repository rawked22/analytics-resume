import { useState } from 'react';
import type { MethodologyData } from '../domain/methodology';
import { formatPct, formatUSD } from '../lib/format';

/** Auditable appendix: sources, methods, caveats, and a reconciliation check. */
export function Methodology({ data }: { data: MethodologyData }): JSX.Element {
  const [open, setOpen] = useState(false);
  const r = data.reconciliation;

  return (
    <section className="mb-6">
      <button
        onClick={() => setOpen((o) => !o)}
        className="flex items-center gap-2 text-text-secondary text-2xs uppercase tracking-widest hover:text-accent"
      >
        <span>{open ? '▾' : '▸'}</span> methodology, sources &amp; reconciliation
      </button>

      {open && (
        <div className="terminal-card p-4 mt-2 grid grid-cols-1 lg:grid-cols-3 gap-5">
          <div>
            <div className="text-accent text-2xs uppercase tracking-wide mb-2">Sources</div>
            <ul className="space-y-2">
              {data.sources.map((s) => (
                <li key={s.name} className="text-2xs">
                  <span className="text-text-primary">{s.name}</span>
                  <span className="text-text-muted"> — {s.note}</span>
                </li>
              ))}
            </ul>
            <div className="text-accent text-2xs uppercase tracking-wide mt-4 mb-2">Reconciliation</div>
            <div className="text-2xs text-text-secondary leading-relaxed">
              FY{r.fiscal_year}: analyzed total{' '}
              <span className="text-text-primary">{formatUSD(r.analyzed_total)}</span> vs API national
              aggregate <span className="text-text-primary">{formatUSD(r.api_national_total)}</span> —{' '}
              <span className="text-accent">{formatPct(r.match)} match</span>. {r.note}
            </div>
          </div>

          <div>
            <div className="text-accent text-2xs uppercase tracking-wide mb-2">Method</div>
            <ul className="space-y-1.5">
              {data.methods.map((m, i) => (
                <li key={i} className="text-2xs text-text-secondary leading-relaxed">• {m}</li>
              ))}
            </ul>
          </div>

          <div>
            <div className="text-warning text-2xs uppercase tracking-wide mb-2">Caveats &amp; limits</div>
            <ul className="space-y-1.5">
              {data.caveats.map((c, i) => (
                <li key={i} className="text-2xs text-text-secondary leading-relaxed">• {c}</li>
              ))}
            </ul>
          </div>
        </div>
      )}
    </section>
  );
}
