import { shortCompany, type CompaniesData, type CompanyProfile } from '../domain/companies';
import { formatPct, formatUSD } from '../lib/format';

interface Props {
  data: CompaniesData;
}

function Stat({ value, label }: { value: string; label: string }): JSX.Element {
  return (
    <div className="terminal-card p-3">
      <div className="text-accent text-lg">{value}</div>
      <div className="text-text-muted text-2xs uppercase tracking-wide leading-tight mt-0.5">{label}</div>
    </div>
  );
}

function Row({ p, max }: { p: CompanyProfile; max: number }): JSX.Element {
  return (
    <div className="flex items-center gap-2 py-1.5 px-1 text-xs border-b border-border/60 last:border-0">
      <span className="w-40 sm:w-48 shrink-0 truncate text-text-primary">{shortCompany(p.name)}</span>
      <span className="w-14 shrink-0 text-right tabular-nums text-text-secondary">{formatUSD(p.it_amount)}</span>
      <span className="w-24 shrink-0 text-2xs text-text-muted truncate hidden sm:block">
        {p.hq_city ? `${p.hq_city}, ${p.hq_state}` : (p.hq_state ?? '—')}
      </span>
      <span
        className={`w-12 shrink-0 text-center text-2xs rounded-sm py-0.5 ${
          p.size === 'small' ? 'bg-accent-teal/15 text-accent-teal' : 'text-text-muted'
        }`}
      >
        {p.size}
      </span>
      {/* market breadth dots */}
      <span className="w-16 shrink-0 hidden md:flex gap-0.5" title={`active in ${p.market_breadth} of ${max} IT markets`}>
        {Array.from({ length: max }, (_, i) => (
          <span key={i} className="w-1.5 h-3 rounded-sm" style={{ backgroundColor: i < p.market_breadth ? '#22c55e' : '#1e1e1e' }} />
        ))}
      </span>
      <span className="flex-1 flex flex-wrap gap-1 justify-end">
        {p.flags.slice(0, 2).map((f) => (
          <span key={f} className="text-2xs px-1.5 py-0.5 border border-border rounded-sm text-text-secondary">{f}</span>
        ))}
        {p.consolidated && p.parent && (
          <span className="text-2xs text-text-muted hidden lg:inline truncate max-w-32">↳ {shortCompany(p.parent)}</span>
        )}
      </span>
    </div>
  );
}

/** "Anatomy of a Federal IT Winner": what the winning companies have in common. */
export function CompanyProfiles({ data }: Props): JSX.Element {
  const c = data.commonalities;
  const maxBreadth = c.total_markets;
  const topStates = Object.entries(c.hq_state_dist).slice(0, 5);
  const stateMax = Math.max(...topStates.map(([, n]) => n), 1);

  return (
    <section className="mb-6">
      <h2 className="font-heading text-lg uppercase tracking-wider text-accent-teal mb-1">
        &gt; who wins // anatomy of a federal IT contractor
      </h2>
      <p className="text-text-secondary text-xs mb-3">
        Profiling the {c.n} largest federal IT winners. The archetype: {c.archetype}.
      </p>

      <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 mb-4">
        <Stat value={formatPct(c.dc_metro_share)} label="HQ in DC metro (VA/MD/DC)" />
        <Stat value={formatPct(c.large_share)} label="Large businesses" />
        <Stat value={formatPct(c.consolidated_share)} label="Subsidiary of a parent" />
        <Stat value={`${c.avg_breadth.toFixed(1)}/${c.total_markets}`} label="Avg IT markets each" />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        <div className="lg:col-span-2 terminal-card p-4">
          <div className="flex items-center gap-2 text-2xs text-text-muted uppercase tracking-wide mb-2 px-1">
            <span className="w-40 sm:w-48">company</span>
            <span className="w-14 text-right">FY IT $</span>
            <span className="w-24 hidden sm:block">HQ</span>
            <span className="w-12 text-center">size</span>
            <span className="w-16 hidden md:block">breadth</span>
            <span className="flex-1 text-right">flags / parent</span>
          </div>
          {data.profiles.slice(0, 12).map((p) => <Row key={p.name} p={p} max={maxBreadth} />)}
        </div>

        <div className="lg:col-span-1 terminal-card p-4">
          <div className="text-text-muted text-2xs uppercase tracking-wide mb-2">
            Where they're headquartered
          </div>
          {topStates.map(([st, n]) => (
            <div key={st} className="flex items-center gap-2 text-xs py-1">
              <span className="w-7 text-text-secondary">{st}</span>
              <span className="flex-1 h-3 bg-surface rounded-sm overflow-hidden">
                <span className="h-full block bg-accent-teal" style={{ width: `${(n / stateMax) * 100}%` }} />
              </span>
              <span className="w-6 text-right text-text-muted">{n}</span>
            </div>
          ))}
          <p className="text-2xs text-text-muted mt-3 leading-relaxed">
            {formatPct(c.va_share)} are headquartered in Virginia alone — the Beltway IT cluster.
            The rare small-business winners tend to hold veteran- or woman-owned set-aside status.
          </p>
        </div>
      </div>
    </section>
  );
}
