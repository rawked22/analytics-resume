import {
  entrenchmentLabel,
  type Forecast,
  type ForwardData,
  type Recompete,
} from '../domain/forward';
import { formatSignedPct, formatUSD } from '../lib/format';

const W = 620;
const H = 200;
const PAD = { l: 8, r: 8, t: 12, b: 22 };

function ForecastChart({ f }: { f: Forecast }): JSX.Element {
  const histYears = Object.keys(f.history).map(Number).sort((a, b) => a - b);
  const fcYears = f.forecast.map((p) => p.year);
  const years = [...histYears, ...fcYears];
  const xMin = years[0];
  const xMax = years[years.length - 1];
  const yMax = Math.max(...Object.values(f.history), ...f.forecast.map((p) => p.upper)) * 1.05;

  const x = (yr: number) => PAD.l + ((yr - xMin) / (xMax - xMin)) * (W - PAD.l - PAD.r);
  const y = (v: number) => H - PAD.b - (v / yMax) * (H - PAD.t - PAD.b);

  const histPts = histYears.map((yr) => `${x(yr)},${y(f.history[String(yr)])}`);
  const lastHist = histYears[histYears.length - 1];
  // confidence band polygon: from last actual, along uppers, back along lowers
  const upper = [`${x(lastHist)},${y(f.history[String(lastHist)])}`, ...f.forecast.map((p) => `${x(p.year)},${y(p.upper)}`)];
  const lower = [...f.forecast.map((p) => `${x(p.year)},${y(p.lower)}`).reverse(), `${x(lastHist)},${y(f.history[String(lastHist)])}`];
  const band = [...upper, ...lower].join(' ');
  const fcLine = [`${x(lastHist)},${y(f.history[String(lastHist)])}`, ...f.forecast.map((p) => `${x(p.year)},${y(p.forecast)}`)];

  return (
    <svg viewBox={`0 0 ${W} ${H}`} className="w-full h-auto">
      <polygon points={band} fill="rgba(20,184,166,0.18)" />
      <polyline points={histPts.join(' ')} fill="none" stroke="#22c55e" strokeWidth={2} />
      <polyline points={fcLine.join(' ')} fill="none" stroke="#14b8a6" strokeWidth={2} strokeDasharray="5 4" />
      {histYears.map((yr) => (
        <circle key={yr} cx={x(yr)} cy={y(f.history[String(yr)])} r={2.5} fill="#22c55e" />
      ))}
      {f.forecast.map((p) => (
        <g key={p.year}>
          <circle cx={x(p.year)} cy={y(p.forecast)} r={2.5} fill="#14b8a6" />
          <text x={x(p.year)} y={y(p.upper) - 4} textAnchor="middle" fontSize={9} fill="#14b8a6">
            {formatUSD(p.forecast)}
          </text>
        </g>
      ))}
      {years.map((yr) => (
        <text key={yr} x={x(yr)} y={H - 6} textAnchor="middle" fontSize={9}
          fill={fcYears.includes(yr) ? '#14b8a6' : '#666666'}>
          {`FY${String(yr).slice(2)}`}
        </text>
      ))}
    </svg>
  );
}

function RecompeteRow({ r }: { r: Recompete }): JSX.Element {
  const ent = entrenchmentLabel(r.incumbent_entrenchment);
  return (
    <div className="flex items-center gap-2 py-1.5 px-1 text-xs border-b border-border/60 last:border-0">
      <span className="w-20 shrink-0 text-2xs text-text-muted tabular-nums">{r.end_date}</span>
      <span className="w-14 shrink-0 text-right tabular-nums text-text-secondary">{formatUSD(r.amount)}</span>
      <span className="flex-1 truncate text-text-primary">{(r.recipient ?? '').replace(/,?\s+(INC|LLC|CORP).*$/i, '')}</span>
      <span className="w-28 shrink-0 truncate text-2xs text-text-muted hidden sm:block">{r.agency}</span>
      <span className="w-20 shrink-0 text-right text-2xs" style={{ color: ent.color }}>{ent.label}</span>
    </div>
  );
}

/** Forward look: forecast (with uncertainty), benchmarks, and the recompete pipeline. */
export function ForwardLook({ data }: { data: ForwardData }): JSX.Element {
  const maxCagr = Math.max(...data.benchmarks.map((b) => b.cagr), 0.01);
  const nextFc = data.forecast.forecast[data.forecast.forecast.length - 1];

  return (
    <section className="mb-6">
      <h2 className="font-heading text-lg uppercase tracking-wider text-accent mb-1">
        &gt; forward look // forecast, benchmarks &amp; recompetes
      </h2>
      <p className="text-text-secondary text-xs mb-3">
        Trend points to <span className="text-accent-teal">{formatUSD(nextFc.forecast)}</span> in
        FY{nextFc.year} (95% band {formatUSD(nextFc.lower)}–{formatUSD(nextFc.upper)}), and{' '}
        <span className="text-accent">{formatUSD(data.recompete_total)}</span> of IT work is up for
        recompete within {data.window_months} months.
      </p>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        <div className="lg:col-span-2 terminal-card p-4">
          <div className="text-text-muted text-2xs uppercase tracking-wide mb-1">
            IT sector forecast · shaded = 95% prediction interval
          </div>
          <ForecastChart f={data.forecast} />
          <p className="text-2xs text-text-muted mt-1">{data.forecast.method}.</p>
        </div>

        <div className="lg:col-span-1 terminal-card p-4">
          <div className="text-text-muted text-2xs uppercase tracking-wide mb-2">
            Growth benchmark · 5-yr CAGR
          </div>
          {data.benchmarks.map((b) => (
            <div key={b.key} className="flex items-center gap-2 text-xs py-1" title={b.source}>
              <span className="w-32 shrink-0 truncate text-text-secondary">{b.label}</span>
              <span className="flex-1 h-3 bg-surface rounded-sm overflow-hidden">
                <span className="h-full block" style={{
                  width: `${(b.cagr / maxCagr) * 100}%`,
                  backgroundColor: b.kind === 'internal' ? '#22c55e' : '#3b82f6',
                }} />
              </span>
              <span className="w-12 text-right tabular-nums text-text-secondary">{formatSignedPct(b.cagr)}</span>
            </div>
          ))}
          <p className="text-2xs text-text-muted mt-2 leading-relaxed">
            Federal IT outpaces overall federal contracting but roughly tracks the broader economy.
            External CAGRs flattered by a COVID-depressed 2020 base.
          </p>
        </div>
      </div>

      <div className="terminal-card p-4 mt-4">
        <div className="flex items-baseline justify-between mb-2">
          <span className="text-text-muted text-2xs uppercase tracking-wide">
            Recompete pipeline · largest IT contracts expiring by {data.window_months}mo
          </span>
          <span className="text-text-muted text-2xs">incumbent market = how locked-in</span>
        </div>
        <div className="flex items-center gap-2 text-2xs text-text-muted uppercase tracking-wide mb-1 px-1">
          <span className="w-20">expires</span>
          <span className="w-14 text-right">value</span>
          <span className="flex-1">incumbent</span>
          <span className="w-28 hidden sm:block">agency</span>
          <span className="w-20 text-right">market</span>
        </div>
        {data.recompete.map((r) => <RecompeteRow key={r.award_id} r={r} />)}
      </div>
      <p className="text-2xs text-text-muted mt-2">
        Forecast is a naive trend extrapolation on 5 annual points — directional, not a commitment.
        Recompetes are current period-of-performance end dates; incumbents often re-win.
      </p>
    </section>
  );
}
