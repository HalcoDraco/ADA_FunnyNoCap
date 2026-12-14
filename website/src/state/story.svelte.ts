// Shared scroll/step state across islands (T2 field names, I3 M-1; D20 path; X1 §4.2). Owner: B1.
// Same rules as reader.svelte.ts: one $state object, mutate fields, never at component top level or in SSR.
// Writers: the scene's scrollySteps() onStep callback AND the scene's own state pills (every state must be
// reachable by a button, v1 rule). Readers: the scene's chart island.
// Defaults = the state each h2 claims, which is also the SSR state (D12, X2 §0.3), so hydration does not
// change the picture. Need another field? Ask B1 (NOTES.md §3).

export type S07Feature = 'exclamation' | 'mean_word_len' | 'surprisal';
export type S09Mode = 'mix' | 'magnify' | 'strips';

export interface Story {
  /** s04 exposure: 0 "Even: the Reaper", 1 "Uneven example", 2 "All pools" (h2 state: 2). Owner B3. */
  s04: 0 | 1 | 2;
  /** s06 similarity, v1 state ids: 0 Reaper's map, 3 All pools, 2 Even contests by tenth, 1 Reaper by tenth (h2: 3). Owner B3. */
  s06: 0 | 1 | 2 | 3;
  /** s07 wording guess: the features the reader picked (an array: $state does not track Set). Owner B4. */
  s07Guess: S07Feature[];
  /** s09 mode + selected contest tile (-1 = all 22 pooled). Owner B5. */
  s09: { mode: S09Mode; sel: number };
  /** s10 view index. Owner B5. */
  s10: number;
}

export const story: Story = $state({
  s04: 2,
  s06: 3,
  s07Guess: [],
  s09: { mode: 'mix', sel: -1 },
  s10: 0,
});
