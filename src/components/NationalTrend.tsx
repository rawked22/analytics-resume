import type { NationalSummary } from '../domain/geo';
import { formatSignedPct, formatUSD } from '../lib/format';

interface Props {
  national: NationalSummary;
}

const W = 320;
const H = 90;

/** National contract $ by fiscal year, with per-year YoY callouts. */
export function NationalTrend({ national }: Props): JSX.Element {
  const ys = national.fiscal_years;
  const vals = ys.map((y) => national.by_year[String(y)]);
  const max = Math.max(...vals);
  const min = Math.min(...vals);
  const span = max - min || 1;
  const stepX = W / (ys.length - 1);
  const pt = (v: number, i: number) => {
    const x = i * stepX;
    const y = H - ((v - min) / span) * (H - 16) - 8;
    return [x, y] as const;
  };
  const pts = vals.map((v, i) => pt(v, i));

  return (
    <div className="terminal-card p-4">
      <div className="flex items-baseline justify-between mb-2">
        <span className="text-text-muted text-2xs uppercase tracking-wide">
          National contract $ &middot; FY{ys[0]}–FY{ys[ys.length - 1]}
        </span>
        <span className="text-accent text-sm">{formatSignedPct(national.national_cagr)} CAGR</span>
      </div>
      <svg viewBox={`0 0 ${W} ${H + 18}`} className="w-full h-auto overflow-visible">
        <polyline points={pts.map((p) => p.join(',')).join(' ')} fill="none" stroke="#22c55e" strokeWidth={1.5} />
        {pts.map(([x, y], i) => (
          <g key={ys[i]}>
            <circle cx={x} cy={y} r={2.5} fill="#22c55e" />
            <text x={x} y={H + 12} textAnchor="middle" fontSize={9} fill="#666666">
              {`'${String(ys[i]).slice(2)}`}
            </text>
            {i > 0 && (
              <text x={x} y={y - 7} textAnchor="middle" fontSize={8}
                fill={national.yoy[String(ys[i])] >= 0 ? '#22c55e' : '#ef4444'}>
                {formatSignedPct(national.yoy[String(ys[i])])}
              </text>
            )}
          </g>
        ))}
      </svg>
      <div className="flex justify-between text-2xs text-text-muted mt-1">
        <span>{formatUSD(vals[0])}</span>
        <span>{formatUSD(vals[vals.length - 1])}</span>
      </div>
    </div>
  );
}
