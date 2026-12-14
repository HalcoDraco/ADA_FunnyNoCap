# D1: data-story patterns people love, mapped to our scenes

Sources were checked on 14 Dec 2026. NYT pages are paywalled, so they were checked through linked write-ups. Numbers here are quoted from BRIEF.md and must be re-sourced from `facts/`.

## Top 8 patterns (in priority order)

### 1. Play first, explain later (bookended game)
- **What:** The reader acts before reading. Their answer becomes data and is paid off at the end.
- **Example:** Pudding, *The Birthday Paradox Experiment*. https://pudding.cool/2018/04/birthday-paradox/
  - It asks for your birthday and a guess, adds you to live charts, then runs groups at "hyperspeed".
- **Scene 0:**
  - About 5 caption pairs from 636, one tap each, with a one-line instruction.
  - After each tap, reveal the crowd's preference immediately.
  - A running score chip ("You 3/5") stays pinned in a corner and returns in Scene 8.
- **Scene 8:** The same mechanic on held-out pairs, now against the Model and the Coin.
- All state stays in the page. Nothing is fetched.

### 2. Guess, then reveal ("You Draw It")
- **What:** The reader commits to a prediction, and the reveal shows the gap. Distill calls this "prompting self-reflection".
- **Examples:**
  - NYT Upshot, *You Draw It: How Family Income Affects College Chances*. https://www.nytimes.com/interactive/2015/05/28/upshot/you-draw-it-how-family-income-affects-childrens-college-chances.html (write-up: https://flowingdata.com/2015/05/28/compare-your-curve-to-reality-for-income-percentile-versus-college-attendance/)
  - Taxonomy: https://distill.pub/2020/communicating-with-interactive-articles/
- **Our scenes:** At most one guess per scene, and four in total.
  - **Scene 5:** A slider asks "In how many of 381 contests does shorter win?" The reveal shows 371/381.
  - **Scene 4:** "Do captions shown more often rate higher?" The reveal shows 0.03 for evenly exposed pools vs 0.96 for adaptive ones.
  - **Scene 9:** Guess the news effect, then see the 22-contest result.
- Every guess is tap-only at 360 px and has a "skip" link.

### 3. One item, then zoom out to all (636 → 381 pools)
- **What:** Start with one concrete example, then pull back to show whether it is typical.
- **Examples:**
  - Pudding, *Are Pop Lyrics Getting More Repetitive?* goes from one song ("Cheap Thrills") to 15,000 songs. https://pudding.cool/2017/05/song-repetition/
  - Reuters, *Drowning in Plastic* goes from one bottle to a pile next to landmarks. https://graphics.reuters.com/ENVIRONMENT-PLASTIC/0100B275155/index.html (write-up: https://coolinfographics.com/blog/2020/1/29/drowning-in-plastic)
- **Scenes 5, 6, 7 and 9** share the same three beats, so readers learn the grammar once:
  1. Two 636 captions, with the feature highlighted in the text.
  2. The full 636 pool as a dot strip, with this example's dot lit.
  3. A 381-dot unit chart, one dot per contest, coloured held / didn't hold.
- The 636 dot keeps its colour as it joins the 381.

### 4. Short sticky scrollytelling, only where something moves
- **What:** A pinned graphic with text steps scrolling past. The Pudding's rule is to scroll only for meaningful transitions and stack static charts otherwise.
- **Sources:** https://pudding.cool/process/scrollytelling-sticky/ and https://pudding.cool/process/responsive-scrollytelling/
  - Use CSS `position: sticky`.
  - Do not use `vh` units, steppers, swipe or hover.
- **Use sticky sequences in only three places, 3 to 4 steps each:**
  - **Scene 3:** Votes 1/2/3 → mean rating → rank among the 636 captions.
  - **Scene 4:** 381 pools → split into 22 vs 359 → exposure-vs-rating scatter for each group.
  - **Scene 6:** One caption → its neighbours → a density score.
- Every other scene is a stacked static figure.
- With `prefers-reduced-motion`, show each final state directly.

### 5. Annotate on the chart and colour-match the prose
- **What:** Put labels on the marks, with no legends. Each title is a sentence verdict. Words in the text share the colour of the series they name.
- **Examples:**
  - Ciechanowski, *Mechanical Watch*: part names in the text are coloured like the parts, and each demo adds one piece. https://ciechanow.ski/mechanical-watch/
  - The Pudding lyrics piece labels outliers directly on the chart.
- **Ours:**
  - Titles like "Shorter captions win in almost every contest".
  - The 636 dot is labelled "Reaper" on every chart.
  - Tap, not hover, shows a caption's text.

### 6. Friendly uncertainty: make chance a visible opponent
- **What:** Show what noise alone would produce, not only error bars.
- **Examples:**
  - Upshot, *How Not to Be Misled by the Jobs Report*, animates possible outcomes from noise alone (hypothetical outcome plots). https://medium.com/@uwdata/hypothetical-outcome-plots-hops-help-users-separate-signal-from-noise-870d4e2b75d7
  - FiveThirtyEight, *Science Isn't Broken*: you p-hack your own "result". https://fivethirtyeight.com/features/science-isnt-broken/
- **Scene 8:**
  - 20 jittering "coin players" hover around 50%.
  - The Model's ~53% and the reader's score sit on the same axis.
  - The message: an honest "slightly better than a coin flip".
- **Scenes 9 and 10:**
  - A "post hoc" badge marks post-hoc results.
  - Scene 10 carries a visible "Extension: 2016–2024" ribbon.
  - Contest 540 appears only in a footnote.
- **Every scene:** End with a single muted "Caveat:" line.

### 7. Recurring characters
- **Examples:**
  - Nicky Case, *The Evolution of Trust*: named strategies (Copycat, Cheater) return in every round. https://ncase.me/trust/
  - ADA 2023 top-10 *Bob's journey to adminship* follows one persona. https://dioday45.github.io/TheDataFreaks/
- **Our cast (five, maximum):**
  - **You**
  - **The Reaper** (drawing 636)
  - **The Crowd**
  - **The Model** (~53%)
  - **The Coin** (50%)
- Each has one colour and one simple glyph, with nothing in New Yorker style.
- The cast is introduced in Scene 2, duels in Scene 8 and reunites in Scene 11.

### 8. Verdict board plus a screenshot-able personal result
- **What:** End with a scannable summary of the claims and the reader's own result. A personal result is the strongest share trigger: the NYT dialect quiz, which ended in a personal map, was the paper's most popular piece of 2013. https://knightlab.northwestern.edu/2014/01/20/behind-the-dialect-map-interactive-how-an-intern-created-the-new-york-times-most-popular-piece-of-content-in-2013/
- **Other examples:**
  - The ADA 2023 #1 (*Human vs AI*) ends with 5 numbered takeaways and one punchline: "humans win this round, but they played under different rules". https://drudilorenzo.github.io/ada-klech-data-story/
  - Pudding, *How Bad Is Your Spotify?*, is built around a personal verdict. https://pudding.cool/2020/12/judge-my-spotify/
- **Scene 11:**
  - Four advice cards, each with a verdict stamp ("Holds", "Weak", "Depends"), its baseline and one caveat.
  - A fifth "Your score" card: You vs Model vs Coin.
  - It fits one phone screen, so readers can screenshot it (downloads are not allowed).
  - End on one punchline sentence.

## Pacing, length, typography
- **Length:** ADA 2023 #1 is about 2,500 words with about 12 figures.
  - Target ≤2,200 words, with ≤150 words and 1 figure per scene.
  - Rhythm per advice scene: claim → 636 example → guess → zoom out → verdict and caveat.
- **Details on demand (Distill):** Each scene gets a closed "How we measured this" disclosure. The math stays in the notebook.
- **Progressive build:** Scene 6 shows TF-IDF first, then MiniLM. Never both at once.
- **Type:**
  - Body text at 18–20 px with a 60–70ch measure.
  - Full-bleed figures between text blocks.
  - Google Fonts only, with no Caslon or Irvin look-alikes.

## Why people share
1. A personal score card (Scene 11).
2. A beatable challenge: "Can you beat a model barely better than a coin?"
3. One counter-intuitive reveal as the hero chart. Likely candidates are Scene 4's 0.03 vs 0.96, or "image fit barely matters" in Scene 6.

## Avoid
- Hover-only tooltips, steppers, carousels and scroll-jacking.
- Controls that answer no question.
- Legends, word clouds, 3D, dual axes, rainbow palettes, and feature-importance bars without a baseline.
- More than 3 paragraphs without a visual.
- More than 4 guesses.
- Causal verbs. Use "is associated with".
- New Yorker branding.
