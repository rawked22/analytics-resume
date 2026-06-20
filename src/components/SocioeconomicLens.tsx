import type { SeRow, Socioeconomic } from '../domain/socioeconomic';
import { formatPct, formatUSD } from '../lib/format';

interface Props {
  data: Socioeconomic;
}

function BarRow({ row, color }: { row: SeRow; color: string }): JSX.Element {
  return (
    <div className="flex items-center gap-2 py-1 text-xs">
      <span className="w-40 shrink-0 truncate text-text-secondary">{row.label}</span>
      <span className="flex-1 h-4 bg-surface rounded-sm overflow-hidden">
        <span className="h-full block" style={{ width: `${Math.min(row.share * 100, 100)}%`, backgroundColor: color }} />
      </span>
      <span className="w-10 shrink-0 text-right tabular-nums" style={{ color }}>{formatPct(row.share)}</span>
      <span className="w-14 shrink-0 text-right text-2xs text-text-muted tabular-nums">{formatUSD(row.amount)}</span>
    </div>
  );
}

/** Set-aside (how competed) vs ownership (who wins) over the IT sector. */
export function SocioeconomicLens({ data }: Props): JSX.Element {
  const fullOpenRow: SeRow = {
    key: 'full_open', label: 'Full & open (no set-aside)',
    amount: data.baseline * data.full_and_open_share, share: data.full_and_open_share,
  };

  return (
    <section className="mb-6">
      <h2 className="font-heading text-lg uppercase tracking-wider text-accent-teal mb-1">
        &gt; set-aside &amp; ownership lens
      </h2>
      <p className="text-text-secondary text-xs mb-3">
        <span className="text-accent">{formatPct(data.small_business_ownership_share)}</span> of
        federal IT dollars reach small businesses — but only{' '}
        <span className="text-warning">{formatPct(data.small_business_setaside_share)}</span> flow
        through formal small-business set-asides. Most small and diverse firms are{' '}
        <span className="text-text-primary">winning in open competition</span>, not on reserved
        contracts.
      </p>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        {/* ownership */}
        <div className="terminal-card p-4">
          <div className="text-text-muted text-2xs uppercase tracking-wide mb-1">
            Who wins it · by business ownership
          </div>
          <p className="text-text-muted text-2xs mb-2">
            Share of IT $ to firms with each status. Categories overlap — a firm can be several.
          </p>
          {data.ownership.map((r) => <BarRow key={r.key} row={r} color="#14b8a6" />)}
        </div>

        {/* set-aside vehicle */}
        <div className="terminal-card p-4">
          <div className="text-text-muted text-2xs uppercase tracking-wide mb-1">
            How it's competed · set-aside vehicle
          </div>
          <p className="text-text-muted text-2xs mb-2">
            Share of IT $ reserved through each vehicle. Mutually exclusive; the rest is full & open.
          </p>
          {data.set_asides.map((r) => <BarRow key={r.key} row={r} color="#eab308" />)}
          <div className="border-t border-border mt-1 pt-1">
            <BarRow row={fullOpenRow} color="#3b82f6" />
          </div>
        </div>
      </div>
    </section>
  );
}
