import { captureColor } from '../domain/geo';
import {
  marketsInCategory,
  sortedYears,
  type ITMarket,
  type ITSectorData,
} from '../domain/itSector';
import { formatPct, formatSignedPct, formatUSD } from '../lib/format';
import { Sparkline } from './Sparkline';

interface Props {
  data: ITSectorData;
  nationalCagr: number;
}

function MarketRow({ m }: { m: ITMarket }): JSX.Element {
  const color = captureColor(m.capture);
  const growthColor = m.cagr >= 0 ? '#22c55e' : '#ef4444';
  return (
    <div className="flex items-center gap-3 py-1.5 px-1 text-xs border-b border-border/60 last:border-0">
      <span className="w-40 sm:w-52 shrink-0 truncate text-text-primary">{m.name}</span>
      <span className="w-14 shrink-0 text-right tabular-nums text-text-secondary">
        {formatUSD(m.fy_total)}
      </span>
      <span className="w-12 shrink-0 text-right tabular-nums" style={{ color: growthColor }}>
        {formatSignedPct(m.cagr)}
      </span>
      {/* capture bar */}
      <span className="flex-1 h-3 bg-surface rounded-sm overflow-hidden min-w-12" title={`top vendor ${formatPct(m.top1_share)}`}>
        <span className="h-full block" style={{ width: `${Math.max(m.top1_share * 100, 2)}%`, backgroundColor: color }} />
      </span>
      <span className="w-36 shrink-0 text-2xs text-text-muted truncate hidden md:block">
        {m.top1_vendor ? `${m.top1_vendor.replace(/,?\s+(INC|LLC|CORP|CORPORATION|L\.?P\.?|CO)\.?$/i, '')} ${formatPct(m.top1_share)}` : '—'}
      </span>
    </div>
  );
}

/** The federal IT-sector deep dive: size, growth, capture per market. */
export function ITSector({ data, nationalCagr }: Props): JSX.Element {
  const trend = sortedYears(data.sector_by_year).map((y) => data.sector_by_year[String(y)]);
  const leadVendor = data.top_vendors[0];

  return (
    <section className="mb-6">
      <h2 className="font-heading text-lg uppercase tracking-wider text-accent-teal mb-1">
        &gt; deep dive // federal IT &amp; computer systems
      </h2>
      <p className="text-text-secondary text-xs mb-3">
        Federal IT is <span className="text-text-primary">{formatUSD(data.sector_fy_total)}</span> in
        FY{data.framing_year} ({formatPct(data.sector_share_of_federal)} of all federal contracts),
        growing <span className="text-accent">{formatSignedPct(data.sector_cagr)}/yr</span> — more
        than double the {formatSignedPct(nationalCagr)} federal rate. And it is{' '}
        <span className="text-accent">wide open</span>: the largest vendor,{' '}
        {leadVendor?.name.replace(/,?\s+(INC|LLC|CORP|CORPORATION).*$/i, '')}, holds just{' '}
        {formatPct(leadVendor?.share ?? 0)} of it.
      </p>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        {/* markets by category */}
        <div className="lg:col-span-2 terminal-card p-4">
          <div className="flex items-center gap-3 text-2xs text-text-muted uppercase tracking-wide mb-2 px-1">
            <span className="w-40 sm:w-52">market</span>
            <span className="w-14 text-right">FY{data.framing_year}</span>
            <span className="w-12 text-right">CAGR</span>
            <span className="flex-1">top-vendor share (capture)</span>
            <span className="w-36 hidden md:block">leader</span>
          </div>
          {data.categories.map((cat) => (
            <div key={cat.name} className="mb-2">
              <div className="flex items-baseline justify-between bg-surface/60 px-1 py-1 rounded-sm">
                <span className="text-accent-teal text-2xs uppercase tracking-wide">{cat.name}</span>
                <span className="text-text-muted text-2xs">{formatUSD(cat.fy_total)}</span>
              </div>
              {marketsInCategory(data, cat.name).map((m) => <MarketRow key={m.key} m={m} />)}
            </div>
          ))}
        </div>

        {/* sector trend + top vendors */}
        <div className="lg:col-span-1 flex flex-col gap-4">
          <div className="terminal-card p-4">
            <div className="text-text-muted text-2xs uppercase tracking-wide mb-1">
              Sector trend · FY{sortedYears(data.sector_by_year)[0]}–FY{data.framing_year}
            </div>
            <Sparkline values={trend} color="#14b8a6" width={240} />
            <div className="flex justify-between text-2xs text-text-muted mt-1">
              <span>{formatUSD(trend[0])}</span>
              <span>{formatUSD(trend[trend.length - 1])}</span>
            </div>
          </div>
          <div className="terminal-card p-4">
            <div className="text-text-muted text-2xs uppercase tracking-wide mb-2">
              Top federal IT vendors (FY{data.framing_year})
            </div>
            {data.top_vendors.slice(0, 6).map((v) => (
              <div key={v.name} className="flex items-center gap-2 text-2xs py-0.5">
                <span className="flex-1 truncate text-text-secondary">{v.name}</span>
                <span className="w-16 h-2 bg-surface rounded-sm overflow-hidden">
                  <span className="h-full block bg-accent-teal" style={{ width: `${Math.min(v.share * 100 * 8, 100)}%` }} />
                </span>
                <span className="w-16 text-right text-text-muted">{formatUSD(v.amount)}</span>
              </div>
            ))}
          </div>
        </div>
      </div>
    </section>
  );
}
