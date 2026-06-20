/** Types for the IT set-aside / ownership lens. */

export interface SeRow {
  key: string;
  label: string;
  amount: number;
  share: number;
}

export interface Socioeconomic {
  baseline: number;
  ownership: SeRow[];
  set_asides: SeRow[];
  total_set_aside: number;
  set_aside_share: number;
  full_and_open_share: number;
  small_business_ownership_share: number;
  small_business_setaside_share: number;
}
