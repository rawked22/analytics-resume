import { divergingColor, rampColor, type MetricDef } from '../domain/geo';
import { formatMetric } from '../lib/format';

interface Props {
  metric: MetricDef;
  domain: number;
}

/** Gradient legend: sequential (low->high) or diverging (-d .. 0 .. +d). */
export function Legend({ metric, domain }: Props): JSX.Element {
  const n = 16;
  if (metric.scale === 'diverging') {
    const stops = Array.from({ length: n }, (_, i) => {
      const t = (i / (n - 1)) * 2 - 1; // -1 .. 1
      return divergingColor(t, metric.hot);
    });
    return (
      <div className="flex items-center gap-3">
        <span className="text-2xs text-text-muted">{formatMetric(-domain, metric)}</span>
        <div className="flex h-3 flex-1 overflow-hidden rounded-sm border border-border">
          {stops.map((c, i) => <div key={i} className="flex-1" style={{ backgroundColor: c }} />)}
        </div>
        <span className="text-2xs text-text-muted">{formatMetric(domain, metric)}</span>
      </div>
    );
  }
  const stops = Array.from({ length: n }, (_, i) => rampColor(i / (n - 1), metric.hot));
  return (
    <div className="flex items-center gap-3">
      <span className="text-2xs text-text-muted">low</span>
      <div className="flex h-3 flex-1 overflow-hidden rounded-sm border border-border">
        {stops.map((c, i) => <div key={i} className="flex-1" style={{ backgroundColor: c }} />)}
      </div>
      <span className="text-2xs text-text-muted">{formatMetric(domain, metric)}</span>
    </div>
  );
}
