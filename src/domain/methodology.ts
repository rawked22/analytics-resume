/** Types for the methodology / reconciliation appendix. */

export interface MethodologyData {
  sources: { name: string; note: string }[];
  methods: string[];
  caveats: string[];
  reconciliation: {
    fiscal_year: number;
    analyzed_total: number;
    api_national_total: number;
    match: number;
    note: string;
  };
}
