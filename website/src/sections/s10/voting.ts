// Plain names of the four voting methods (OV-59e), used by s10 for the per-method bars and the period table. The data
// files keep their own codes: `key` in the ext_split_by_regime rows, `regimes` ("A1 + U") in p3_eras. Readers never
// see the codes or the algorithm names. "Floor and boosted top" is our reading of the vote counts, not a documented
// method (s10 says so, and so does s12).
export const VOTING_METHOD: Record<string, string> = {
  U: 'Even voting',
  A1: 'Mildly adaptive',
  A2: 'Strongly adaptive',
  A3: 'Floor and boosted top',
};
