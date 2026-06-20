interface Props {
  values: number[];
  width?: number;
  height?: number;
  color?: string;
}

/** Minimal SVG sparkline for a state's per-year contract trend. */
export function Sparkline({ values, width = 220, height = 48, color = '#22c55e' }: Props): JSX.Element {
  if (values.length < 2) return <div className="text-text-muted text-2xs">insufficient data</div>;
  const max = Math.max(...values);
  const min = Math.min(...values);
  const span = max - min || 1;
  const stepX = width / (values.length - 1);
  const pts = values.map((v, i) => {
    const x = i * stepX;
    const y = height - ((v - min) / span) * (height - 6) - 3;
    return `${x.toFixed(1)},${y.toFixed(1)}`;
  });
  const [lastX, lastY] = pts[pts.length - 1].split(',').map(Number);
  return (
    <svg width={width} height={height} className="overflow-visible">
      <polyline points={pts.join(' ')} fill="none" stroke={color} strokeWidth={1.5} />
      <circle cx={lastX} cy={lastY} r={2.5} fill={color} />
    </svg>
  );
}
