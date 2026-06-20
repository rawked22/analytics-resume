import type { Mover } from '../domain/geo';
import { formatSignedPct, formatUSD } from '../lib/format';

interface Props {
  risers: Mover[];
  decliners: Mover[];
  onSelect: (state: string) => void;
}

function Row({ m, onSelect }: { m: Mover; onSelect: (s: string) => void }): JSX.Element {
  const up = m.cagr >= 0;
  return (
    <button
      onClick={() => onSelect(m.state)}
      className="flex items-center justify-between w-full px-2 py-1 text-xs hover:bg-surface rounded-sm"
    >
      <span className="text-text-secondary truncate">
        <span className="text-text-primary">{m.state}</span> {m.name}
      </span>
      <span className="flex items-center gap-2 shrink-0">
        <span className="text-text-muted text-2xs">{formatUSD(m.total)}</span>
        <span className={up ? 'text-accent' : 'text-error'}>{formatSignedPct(m.cagr)}</span>
      </span>
    </button>
  );
}

/** Fastest-rising and fastest-declining states by 5-yr CAGR (>=$1B). */
export function Movers({ risers, decliners, onSelect }: Props): JSX.Element {
  return (
    <div className="terminal-card p-4">
      <div className="text-text-muted text-2xs uppercase tracking-wide mb-2">
        Momentum &middot; 5-yr CAGR (states &gt; $1B)
      </div>
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
        <div>
          <div className="text-accent text-2xs mb-1">&#9650; rising</div>
          {risers.map((m) => <Row key={m.state} m={m} onSelect={onSelect} />)}
        </div>
        <div>
          <div className="text-error text-2xs mb-1">&#9660; cooling</div>
          {decliners.map((m) => <Row key={m.state} m={m} onSelect={onSelect} />)}
        </div>
      </div>
    </div>
  );
}
