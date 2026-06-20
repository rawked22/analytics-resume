import type { Insight } from '../domain/geo';

const STYLE: Record<Insight['kind'], { tag: string; cls: string; border: string }> = {
  warning: { tag: 'signal', cls: 'text-warning', border: 'border-l-warning' },
  opportunity: { tag: 'opportunity', cls: 'text-accent', border: 'border-l-accent' },
  info: { tag: 'read', cls: 'text-accent-teal', border: 'border-l-accent-teal' },
};

interface Props {
  insights: Insight[];
}

/** The surfaced "what this means" layer: deterministic deductions from the data. */
export function Insights({ insights }: Props): JSX.Element {
  return (
    <section className="mb-6">
      <h2 className="text-text-secondary text-2xs uppercase tracking-widest mb-2">
        &gt; what the numbers say
      </h2>
      <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
        {insights.map((i) => {
          const s = STYLE[i.kind];
          return (
            <div key={i.id} className={`terminal-card border-l-2 ${s.border} p-4`}>
              <div className="flex items-baseline gap-2 mb-1">
                <span className={`text-2xs uppercase tracking-wide ${s.cls}`}>[{s.tag}]</span>
                <span className="text-text-primary text-sm">{i.title}</span>
              </div>
              <p className="text-text-secondary text-xs leading-relaxed">{i.body}</p>
            </div>
          );
        })}
      </div>
    </section>
  );
}
