/** Types for the company-profile ("who wins federal IT") section. */

export interface CompanyProfile {
  name: string;
  it_amount: number;
  hq_state: string | null;
  hq_city: string | null;
  parent: string | null;
  consolidated: boolean;
  size: 'large' | 'small';
  foreign_owned: boolean;
  flags: string[];
  market_breadth: number;
}

export interface Commonalities {
  n: number;
  va_share: number;
  dc_metro_share: number;
  large_share: number;
  foreign_owned: number;
  consolidated_share: number;
  avg_breadth: number;
  total_markets: number;
  hq_state_dist: Record<string, number>;
  flag_dist: Record<string, number>;
  archetype: string;
}

export interface CompaniesData {
  profiles: CompanyProfile[];
  commonalities: Commonalities;
}

/** Strip common corporate suffixes for compact display. */
export function shortCompany(name: string): string {
  return name.replace(/,?\s+(INC|LLC|CORP|CORPORATION|L\.?P\.?|CO|LLP|HOLDINGS?)\.?$/i, '').trim();
}
