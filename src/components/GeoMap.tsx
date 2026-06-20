import { useEffect, useMemo, useState } from 'react';
import { geoAlbersUsa, geoPath } from 'd3-geo';
import { feature } from 'topojson-client';
import type { Feature, FeatureCollection, Geometry } from 'geojson';
import { colorFor, metricDomain, metricValue, type GeoRow, type MetricDef } from '../domain/geo';
import { formatMetric } from '../lib/format';
import { FIPS_TO_USPS } from '../lib/fips';

const WIDTH = 960;
const HEIGHT = 600;
const NEUTRAL = '#0c0c0c';

interface Props {
  rows: GeoRow[];
  metric: MetricDef;
  selected: string | null;
  onHover: (state: string | null) => void;
  onSelect: (state: string | null) => void;
}

interface StateFeature extends Feature<Geometry> {
  id: string;
}

export function GeoMap({ rows, metric, selected, onHover, onSelect }: Props): JSX.Element {
  const [features, setFeatures] = useState<StateFeature[] | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetch('/data/us-states-10m.json')
      .then((r) => (r.ok ? r.json() : Promise.reject(new Error(`HTTP ${r.status}`))))
      // eslint-disable-next-line @typescript-eslint/no-explicit-any
      .then((topo: any) => {
        const fc = feature(topo, topo.objects.states) as unknown as FeatureCollection;
        setFeatures(fc.features as StateFeature[]);
      })
      .catch((e: Error) => setError(e.message));
  }, []);

  const byState = useMemo(() => new Map(rows.map((r) => [r.state, r])), [rows]);
  const domain = useMemo(() => metricDomain(rows, metric), [rows, metric]);
  const path = useMemo(() => {
    const projection = geoAlbersUsa().scale(1280).translate([WIDTH / 2, HEIGHT / 2]);
    return geoPath(projection);
  }, []);

  if (error) return <div className="text-error text-sm">Map failed: {error}</div>;
  if (!features) return <div className="text-text-muted text-sm animate-pulse">&gt; rendering map_</div>;

  return (
    <svg viewBox={`0 0 ${WIDTH} ${HEIGHT}`} className="w-full h-auto" role="img"
      aria-label="US choropleth of federal contract spending">
      <g>
        {features.map((f) => {
          const usps = FIPS_TO_USPS[f.id];
          const row = usps ? byState.get(usps) : undefined;
          const fill = row ? colorFor(row, metric, domain) : NEUTRAL;
          const isSel = selected === usps;
          const value = row ? formatMetric(metricValue(row, metric.key), metric) : 'no data';
          return (
            <path
              key={f.id}
              d={path(f) ?? undefined}
              fill={fill}
              stroke={isSel ? '#4ade80' : '#1e1e1e'}
              strokeWidth={isSel ? 1.8 : 0.5}
              className="cursor-pointer"
              style={{ transition: 'fill 280ms ease' }}
              onMouseEnter={() => usps && onHover(usps)}
              onMouseLeave={() => onHover(null)}
              onClick={() => usps && onSelect(isSel ? null : usps)}
            >
              <title>{row ? `${row.name}: ${value}` : ''}</title>
            </path>
          );
        })}
      </g>
    </svg>
  );
}
