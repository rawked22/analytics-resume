import { useEffect, useMemo, useState } from 'react';
import {
  METRICS,
  metricDomain,
  type Anomalies,
  type Envelope,
  type GeoRow,
  type Insight,
  type MetricKey,
  type NationalSummary,
} from './domain/geo';
import { formatPct, formatSignedPct, formatUSD } from './lib/format';
import { GeoMap } from './components/GeoMap';
import { StateDetail } from './components/StateDetail';
import { Legend } from './components/Legend';
import { NationalTrend } from './components/NationalTrend';
import { Movers } from './components/Movers';
import { Insights } from './components/Insights';
import { AnomalyRadar } from './components/AnomalyRadar';
import { ITSector } from './components/ITSector';
import type { ITSectorData } from './domain/itSector';
import { CompanyProfiles } from './components/CompanyProfiles';
import type { CompaniesData } from './domain/companies';
import { SocioeconomicLens } from './components/SocioeconomicLens';
import type { Socioeconomic } from './domain/socioeconomic';
import { ForwardLook } from './components/ForwardLook';
import type { ForwardData } from './domain/forward';
import { ContractExplorer } from './components/ContractExplorer';
import type { Award } from './domain/explorer';
import { Methodology } from './components/Methodology';
import type { MethodologyData } from './domain/methodology';
import { SectionNav } from './components/SectionNav';
import { Skeleton } from './components/Skeleton';

export function App(): JSX.Element {
  const [geo, setGeo] = useState<Envelope<GeoRow> | null>(null);
  const [national, setNational] = useState<NationalSummary | null>(null);
  const [insights, setInsights] = useState<Insight[]>([]);
  const [anomalies, setAnomalies] = useState<Anomalies | null>(null);
  const [itSector, setItSector] = useState<ITSectorData | null>(null);
  const [companies, setCompanies] = useState<CompaniesData | null>(null);
  const [socio, setSocio] = useState<Socioeconomic | null>(null);
  const [forward, setForward] = useState<ForwardData | null>(null);
  const [awards, setAwards] = useState<Award[]>([]);
  const [methodology, setMethodology] = useState<MethodologyData | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [metricKey, setMetricKey] = useState<MetricKey>('contract_intensity');
  const [hovered, setHovered] = useState<string | null>(null);
  const [selected, setSelected] = useState<string | null>(null);

  useEffect(() => {
    Promise.all([
      fetch('/data/geo.json').then((r) => r.json()),
      fetch('/data/national.json').then((r) => r.json()),
      fetch('/data/insights.json').then((r) => r.json()),
      fetch('/data/anomalies.json').then((r) => r.json()),
      fetch('/data/it_sector.json').then((r) => r.json()),
      fetch('/data/companies.json').then((r) => r.json()),
      fetch('/data/socioeconomic.json').then((r) => r.json()),
      fetch('/data/forward.json').then((r) => r.json()),
      fetch('/data/awards.json').then((r) => r.json()),
      fetch('/data/methodology.json').then((r) => r.json()),
    ])
      .then(
        ([g, n, i, a, it, co, se, fw, aw, me]: [
          Envelope<GeoRow>,
          Envelope<NationalSummary>,
          Envelope<Insight>,
          Envelope<Anomalies>,
          Envelope<ITSectorData>,
          Envelope<CompaniesData>,
          Envelope<Socioeconomic>,
          Envelope<ForwardData>,
          Envelope<Award>,
          Envelope<MethodologyData>,
        ]) => {
          setGeo(g);
          setNational(n.results[0]);
          setInsights(i.results);
          setAnomalies(a.results[0]);
          setItSector(it.results[0]);
          setCompanies(co.results[0]);
          setSocio(se.results[0]);
          setForward(fw.results[0]);
          setAwards(aw.results);
          setMethodology(me.results[0]);
        },
      )
      .catch((e: Error) => setError(e.message));
  }, []);

  const metric = METRICS.find((m) => m.key === metricKey) ?? METRICS[0];
  const rows = geo?.results ?? [];
  const domain = useMemo(() => metricDomain(rows, metric), [rows, metric]);
  const activeState = hovered ?? selected;
  const activeRow: GeoRow | null = activeState
    ? rows.find((r) => r.state === activeState) ?? null
    : null;
  const fys = geo?.meta.fiscal_years ?? [];

  return (
    <div className="min-h-screen px-4 py-6 sm:px-8 max-w-6xl mx-auto">
      <header className="mb-5">
        <h1 className="font-heading text-2xl sm:text-3xl uppercase tracking-wider text-accent">
          &gt; fed-spend-lens
        </h1>
        <p className="text-text-secondary text-sm mt-1">
          U.S. federal contract awards{fys.length > 0 && `, FY${fys[0]}–FY${fys[fys.length - 1]}`} &middot;
          place of performance
        </p>
      </header>

      {error && (
        <div className="terminal-card p-4 text-error text-sm">
          Failed to load data: {error}. Run <code>python -m analysis.build_artifacts</code> first.
        </div>
      )}
      {!geo && !error && <Skeleton />}

      {geo && national && (
        <>
          <SectionNav />

          {/* 1 - Overview: metrics + insights */}
          <div id="overview" className="scroll-mt-20">
          {/* KPI strip */}
          <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-3 mb-6">
            <Stat label="Total awarded" value={formatUSD(national.total)} />
            <Stat label="5-yr CAGR (nominal)" value={formatSignedPct(national.national_cagr)}
              tone={national.national_cagr >= 0 ? 'pos' : 'neg'} />
            <Stat label="5-yr CAGR (real)"
              value={national.real_cagr === null ? '—' : formatSignedPct(national.real_cagr)}
              tone={(national.real_cagr ?? 0) >= 0 ? 'pos' : 'neg'} hint="inflation-adjusted" />
            <Stat label="Latest YoY" value={formatSignedPct(national.latest_yoy)}
              tone={national.latest_yoy >= 0 ? 'pos' : 'neg'} />
            <Stat label="Top-5 concentration" value={formatPct(national.top5_share)} />
            <Stat label="Active states" value={String(national.n_active_states)} />
          </div>

          {/* Surfaced insights */}
          {insights.length > 0 && <Insights insights={insights} />}
          </div>

          {/* 2 - Map & per-state detail */}
          <div id="geography" className="scroll-mt-20">
          <h2 className="text-text-secondary text-2xs uppercase tracking-widest mb-2 mt-2">
            &gt; map &amp; per-state detail
          </h2>

          {/* Metric toggle */}
          <div className="flex flex-wrap gap-2 mb-4">
            {METRICS.map((m) => (
              <button key={m.key} onClick={() => setMetricKey(m.key)}
                className={`px-3 py-1.5 text-xs border rounded-sm transition-colors ${
                  m.key === metricKey
                    ? 'border-accent text-accent glow-green'
                    : 'border-border text-text-secondary hover:border-border-hover'
                }`}>
                {m.label}
              </button>
            ))}
          </div>

          {/* Map + detail */}
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-5">
            <div className="lg:col-span-2 terminal-card p-4">
              <GeoMap rows={rows} metric={metric} selected={selected}
                onHover={setHovered} onSelect={setSelected} />
              <div className="mt-3">
                <Legend metric={metric} domain={domain} />
              </div>
            </div>
            <div className="lg:col-span-1">
              <StateDetail row={activeRow} fiscalYears={fys} />
            </div>
          </div>

          {/* Per-state analytics row */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-5 mt-5 mb-8">
            <NationalTrend national={national} />
            <Movers risers={national.risers} decliners={national.decliners} onSelect={setSelected} />
          </div>
          </div>

          {/* 3 - Anomaly radar */}
          <div id="anomalies" className="scroll-mt-20">
            {anomalies && <AnomalyRadar anomalies={anomalies} onSelectState={setSelected} />}
          </div>

          {/* 4 - Deep dive: federal IT sector */}
          <div id="it-sector" className="scroll-mt-20">
            {itSector && <ITSector data={itSector} nationalCagr={national.national_cagr} />}
          </div>

          {/* 4b/4c - Who wins + set-aside/ownership */}
          <div id="who-wins" className="scroll-mt-20">
            {companies && <CompanyProfiles data={companies} />}
            {socio && <SocioeconomicLens data={socio} />}
          </div>

          {/* 5 - Forward look: forecast, benchmarks, recompetes */}
          <div id="forward" className="scroll-mt-20">
            {forward && <ForwardLook data={forward} />}
          </div>

          {/* 6 - Drill-down: contract explorer */}
          <div id="explorer" className="scroll-mt-20">
            {awards.length > 0 && <ContractExplorer awards={awards} />}
          </div>

          {/* 7 - Methodology / reconciliation appendix */}
          {methodology && <Methodology data={methodology} />}

          <footer className="mt-6 text-2xs text-text-muted">
            Sources: {geo.meta.source}; economic framing from BLS QCEW statewide annual totals.
            Figures are obligated contract dollars; no real-world outcome is implied. "Contracts ÷
            state wages" compares framing-year obligations to total wages paid (a scale comparison,
            not a claim they are the same dollars). Real CAGR deflated by CPI-U.
          </footer>
        </>
      )}
    </div>
  );
}

function Stat({
  label,
  value,
  tone = 'neutral',
  hint,
}: {
  label: string;
  value: string;
  tone?: 'neutral' | 'pos' | 'neg';
  hint?: string;
}): JSX.Element {
  const cls = tone === 'pos' ? 'text-accent' : tone === 'neg' ? 'text-error' : 'text-accent';
  return (
    <div className="terminal-card p-3">
      <div className="text-text-muted text-2xs uppercase tracking-wide">{label}</div>
      <div className={`text-sm mt-1 ${cls}`}>{value}</div>
      {hint && <div className="text-text-muted text-2xs mt-0.5">{hint}</div>}
    </div>
  );
}
