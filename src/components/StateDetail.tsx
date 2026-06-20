import { years, type GeoRow } from '../domain/geo';
import { formatPct, formatPerCapita, formatSignedPct, formatUSD } from '../lib/format';
import { Sparkline } from './Sparkline';

interface Props {
  row: GeoRow | null;
  fiscalYears: number[];
}

function Metric({ label, value, tone = 'primary' }: { label: string; value: string; tone?: 'primary' | 'green' | 'teal' | 'signed-pos' | 'signed-neg' }): JSX.Element {
  const cls = {
    primary: 'text-text-primary',
    green: 'text-accent',
    teal: 'text-accent-teal',
    'signed-pos': 'text-accent',
    'signed-neg': 'text-error',
  }[tone];
  return (
    <div>
      <dt className="text-text-muted text-2xs uppercase">{label}</dt>
      <dd className={`text-sm ${cls}`}>{value}</dd>
    </div>
  );
}

export function StateDetail({ row, fiscalYears }: Props): JSX.Element {
  if (!row) {
    return (
      <div className="terminal-card p-5 h-full flex items-center justify-center text-text-muted text-sm">
        <span>&gt; hover or click a state_</span>
      </div>
    );
  }
  const trend = years(row).map((y) => row.by_year[String(y)]);
  const cagrTone = row.cagr >= 0 ? 'signed-pos' : 'signed-neg';
  const yoyTone = row.yoy_latest >= 0 ? 'signed-pos' : 'signed-neg';
  const shiftTone = row.share_shift_pp >= 0 ? 'signed-pos' : 'signed-neg';

  return (
    <div className="terminal-card p-5 h-full flex flex-col gap-4">
      <div className="flex items-baseline justify-between">
        <div>
          <div className="text-accent font-heading text-xl uppercase tracking-wider">{row.name}</div>
          <div className="text-text-muted text-2xs">{row.state}</div>
        </div>
        <div className="text-text-secondary text-2xs">rank #{row.rank}</div>
      </div>

      <dl className="grid grid-cols-2 gap-3">
        <Metric label={`Total (${fiscalYears.length}yr)`} value={formatUSD(row.total)} />
        <Metric label="Per capita" value={formatPerCapita(row.per_capita)} tone="green" />
        <Metric label="5-yr CAGR" value={formatSignedPct(row.cagr)} tone={cagrTone} />
        <Metric label="Latest YoY" value={formatSignedPct(row.yoy_latest)} tone={yoyTone} />
        <Metric label="National share" value={formatPct(row.national_share)} />
        <Metric label="Nat. share shift" value={`${row.share_shift_pp >= 0 ? '+' : ''}${row.share_shift_pp.toFixed(1)} pp`} tone={shiftTone} />
      </dl>

      {row.state_wages > 0 && (
        <div className="border-t border-border pt-3">
          <div className="text-text-muted text-2xs uppercase mb-2">Economic framing (BLS QCEW)</div>
          <dl className="grid grid-cols-3 gap-3">
            <Metric label="÷ state wages" value={formatPct(row.contract_intensity)} tone="teal" />
            <Metric label="Per worker" value={formatUSD(row.contract_per_worker)} tone="teal" />
            <Metric label="Avg pay" value={formatUSD(row.avg_annual_pay)} />
          </dl>
        </div>
      )}

      <div>
        <div className="text-text-muted text-2xs uppercase mb-1">Contract $ trend</div>
        <Sparkline values={trend} />
        <div className="flex justify-between text-2xs text-text-muted mt-1">
          <span>FY{fiscalYears[0]}</span>
          <span>FY{fiscalYears[fiscalYears.length - 1]}</span>
        </div>
      </div>
    </div>
  );
}
