/** Types + helpers for the federal IT-sector deep dive (pure). */
import type { CaptureLevel } from './geo';

export interface ITMarket {
  key: string;
  name: string;
  category: string;
  codes: string[];
  by_year: Record<string, number>;
  total: number;
  fy_total: number;
  cagr: number;
  top1_vendor: string | null;
  top1_share: number;
  capture: CaptureLevel;
  vendors: { name: string; share: number }[];
}

export interface ITCategory {
  name: string;
  fy_total: number;
  market_keys: string[];
}

export interface ITVendor {
  name: string;
  amount: number;
  share: number;
}

export interface ITSectorData {
  markets: ITMarket[];
  categories: ITCategory[];
  sector_total: number;
  sector_by_year: Record<string, number>;
  sector_fy_total: number;
  sector_cagr: number;
  sector_share_of_federal: number;
  top_vendors: ITVendor[];
  framing_year: number;
}

/** Sorted year values from a by_year map. */
export function sortedYears(byYear: Record<string, number>): number[] {
  return Object.keys(byYear).map(Number).sort((a, b) => a - b);
}

/** Markets belonging to a category, preserving the sector's size order. */
export function marketsInCategory(data: ITSectorData, category: string): ITMarket[] {
  return data.markets.filter((m) => m.category === category);
}
