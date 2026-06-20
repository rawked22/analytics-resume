import { useEffect, useState } from 'react';

const SECTIONS = [
  { id: 'overview', label: 'Overview' },
  { id: 'geography', label: 'Geography' },
  { id: 'anomalies', label: 'Anomalies' },
  { id: 'it-sector', label: 'IT Sector' },
  { id: 'who-wins', label: 'Who Wins' },
  { id: 'forward', label: 'Forward' },
  { id: 'explorer', label: 'Explorer' },
];

/** Sticky in-page nav that highlights the section currently in view. */
export function SectionNav(): JSX.Element {
  const [active, setActive] = useState(SECTIONS[0].id);

  useEffect(() => {
    const observer = new IntersectionObserver(
      (entries) => {
        const visible = entries.filter((e) => e.isIntersecting);
        if (visible.length > 0) setActive(visible[0].target.id);
      },
      { rootMargin: '-45% 0px -50% 0px' },
    );
    SECTIONS.forEach((s) => {
      const el = document.getElementById(s.id);
      if (el) observer.observe(el);
    });
    return () => observer.disconnect();
  }, []);

  return (
    <nav className="sticky top-0 z-20 -mx-4 sm:-mx-8 mb-6 border-b border-border bg-background/90 px-2 sm:px-6 backdrop-blur">
      <div className="flex gap-1 overflow-x-auto scrollbar-hide py-2">
        {SECTIONS.map((s) => (
          <a
            key={s.id}
            href={`#${s.id}`}
            className={`whitespace-nowrap rounded-sm px-3 py-1 text-2xs uppercase tracking-wide transition-colors ${
              active === s.id ? 'bg-surface text-accent' : 'text-text-muted hover:text-text-secondary'
            }`}
          >
            {s.label}
          </a>
        ))}
      </div>
    </nav>
  );
}
