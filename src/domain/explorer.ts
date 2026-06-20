/** Types for the contract explorer (drill-down). */

export interface Award {
  award_id: string;
  recipient: string | null;
  amount: number;
  agency: string | null;
  sub_agency: string | null;
  naics_code: string;
  naics: string | null;
  state: string | null;
  start: string;
  end: string;
  description: string;
}

/** Unique, sorted values of a field across awards (for filter dropdowns). */
export function uniqueValues(awards: Award[], pick: (a: Award) => string | null): string[] {
  const set = new Set<string>();
  for (const a of awards) {
    const v = pick(a);
    if (v) set.add(v);
  }
  return [...set].sort();
}
