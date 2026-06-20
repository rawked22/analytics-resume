import { useMemo, useState } from 'react';
import { uniqueValues, type Award } from '../domain/explorer';
import { formatUSD } from '../lib/format';

interface Props {
  awards: Award[];
}

function Select({
  value, onChange, options, placeholder,
}: {
  value: string; onChange: (v: string) => void; options: string[]; placeholder: string;
}): JSX.Element {
  return (
    <select
      value={value}
      onChange={(e) => onChange(e.target.value)}
      className="bg-surface border border-border rounded-sm px-2 py-1.5 text-xs text-text-secondary max-w-44"
    >
      <option value="">{placeholder}</option>
      {options.map((o) => <option key={o} value={o}>{o}</option>)}
    </select>
  );
}

/** Search/filter/drill the largest IT contracts down to the individual award. */
export function ContractExplorer({ awards }: Props): JSX.Element {
  const [q, setQ] = useState('');
  const [market, setMarket] = useState('');
  const [agency, setAgency] = useState('');
  const [state, setState] = useState('');
  const [open, setOpen] = useState<string | null>(null);

  const markets = useMemo(() => uniqueValues(awards, (a) => a.naics), [awards]);
  const agencies = useMemo(() => uniqueValues(awards, (a) => a.agency), [awards]);
  const states = useMemo(() => uniqueValues(awards, (a) => a.state), [awards]);

  const filtered = useMemo(() => {
    const needle = q.trim().toLowerCase();
    return awards.filter((a) =>
      (!market || a.naics === market) &&
      (!agency || a.agency === agency) &&
      (!state || a.state === state) &&
      (!needle ||
        (a.recipient ?? '').toLowerCase().includes(needle) ||
        (a.description ?? '').toLowerCase().includes(needle)),
    );
  }, [awards, q, market, agency, state]);

  const total = filtered.reduce((s, a) => s + a.amount, 0);
  const reset = () => { setQ(''); setMarket(''); setAgency(''); setState(''); };

  return (
    <section className="mb-6">
      <h2 className="font-heading text-lg uppercase tracking-wider text-accent mb-1">
        &gt; contract explorer // drill to the award
      </h2>
      <p className="text-text-secondary text-xs mb-3">
        The {awards.length} largest federal IT contracts. Search a vendor, or filter by market,
        agency, or state — every number above traces down to these.
      </p>

      <div className="flex flex-wrap gap-2 mb-3">
        <input
          value={q}
          onChange={(e) => setQ(e.target.value)}
          placeholder="search recipient or description…"
          className="bg-surface border border-border rounded-sm px-2 py-1.5 text-xs text-text-primary flex-1 min-w-44 placeholder:text-text-muted"
        />
        <Select value={market} onChange={setMarket} options={markets} placeholder="all markets" />
        <Select value={agency} onChange={setAgency} options={agencies} placeholder="all agencies" />
        <Select value={state} onChange={setState} options={states} placeholder="all states" />
        {(q || market || agency || state) && (
          <button onClick={reset} className="text-xs text-text-muted hover:text-accent px-2">clear</button>
        )}
      </div>

      <div className="terminal-card">
        <div className="flex items-center gap-2 px-3 py-2 text-2xs text-text-muted uppercase tracking-wide border-b border-border">
          <span className="flex-1">recipient</span>
          <span className="w-16 text-right">amount</span>
          <span className="w-32 hidden md:block">market</span>
          <span className="w-20 hidden sm:block">agency</span>
          <span className="w-10 text-center">PoP</span>
          <span className="w-20 text-right">expires</span>
        </div>
        <div className="max-h-96 overflow-y-auto scrollbar-thin">
          {filtered.length === 0 && (
            <div className="px-3 py-6 text-center text-text-muted text-sm">no contracts match</div>
          )}
          {filtered.map((a) => (
            <div key={a.award_id} className="border-b border-border/50 last:border-0">
              <button
                onClick={() => setOpen(open === a.award_id ? null : a.award_id)}
                className="w-full flex items-center gap-2 px-3 py-1.5 text-xs text-left hover:bg-surface/60"
              >
                <span className="flex-1 truncate text-text-primary">{a.recipient}</span>
                <span className="w-16 text-right tabular-nums text-accent">{formatUSD(a.amount)}</span>
                <span className="w-32 truncate text-2xs text-text-muted hidden md:block">{a.naics}</span>
                <span className="w-20 truncate text-2xs text-text-muted hidden sm:block">{a.agency}</span>
                <span className="w-10 text-center text-2xs text-text-secondary">{a.state ?? '—'}</span>
                <span className="w-20 text-right text-2xs text-text-muted tabular-nums">{a.end || '—'}</span>
              </button>
              {open === a.award_id && (
                <div className="px-3 pb-2 text-2xs text-text-secondary">
                  <span className="text-text-muted">{a.award_id}</span> · {a.sub_agency} ·{' '}
                  {a.start}→{a.end}
                  {a.description && <p className="mt-1 text-text-muted leading-relaxed">{a.description}</p>}
                </div>
              )}
            </div>
          ))}
        </div>
        <div className="flex justify-between px-3 py-2 text-2xs text-text-muted border-t border-border">
          <span>{filtered.length} of {awards.length} contracts</span>
          <span>{formatUSD(total)} shown</span>
        </div>
      </div>
    </section>
  );
}
