<script lang="ts">
  // s07 "!" pairs strip (owner B4): gap between the two versions of each pair, in standard errors (v1 s07.js:527-551).
  // Axis -2.5..+2.5 SE; the -2..+2 band is "within the noise (under 2 SE)". Dots in three lanes (lane = pair index
  // mod 3, as v1: lanes carry no data). Used live by BangDuel and server-only (all 7 dots) for no-JS.
  import { num } from '../../utils/format';
  let { gaps, shown, current = -1 }: { gaps: number[]; shown: number[]; current?: number } = $props();
  const D = [-2.5, 2.5];
  const X = (v: number) => Math.round(((Math.max(D[0], Math.min(D[1], v)) - D[0]) / (D[1] - D[0])) * 10000) / 100;
  const TICKS = [-2, -1, 0, 1, 2];
</script>

<div class="strip">
  <span class="strip__band-lab" data-nolint>within the noise (under 2 SE)</span>
  <div class="strip__area">
    <svg class="strip__svg" role="img" aria-label="Gap between the two versions of each pair, in standard errors. Every pair sits inside two standard errors of zero." focusable="false">
      <rect class="strip__band" x="{X(-2)}%" y="0" width="{X(2) - X(-2)}%" height="100%" />
      <line class="zero" x1="{X(0)}%" x2="{X(0)}%" y1="0" y2="100%" />
      <line class="baseline" x1="0" x2="100%" y1="100%" y2="100%" />
      {#each shown as k (k)}
        <circle class="dot fill-ink" cx="{X(gaps[k])}%" cy="{72 - (k % 3) * 22}%" r="6" />
        {#if k === current}<circle class="reaper-ring" cx="{X(gaps[k])}%" cy="{72 - (k % 3) * 22}%" r="10" />{/if}
      {/each}
    </svg>
  </div>
  <div class="strip__ticks" aria-hidden="true">
    {#each TICKS as t (t)}<span class="tick" style:left="{X(t)}%" data-datum>{t === 0 ? '0' : num(t, 0, { sign: true })}</span>{/each}
  </div>
  <div class="strip__ends" aria-hidden="true"><span>← with ’!’ higher</span><span class="ax-x strip__xt">Rating gap between the two versions <small>(in standard errors; one dot per pair)</small></span><span>without ’!’ higher →</span></div>
</div>

<style>
  .strip { display: grid; gap: 0.35rem; }
  .strip__band-lab { justify-self: center; font-size: var(--fs-chart); color: var(--ink-2); }
  .strip__area { position: relative; height: 64px; }
  .strip__svg { position: absolute; inset: 0; width: 100%; height: 100%; overflow: visible; }
  .strip__band { fill: var(--surface-2); }
  :global(.tile) .strip__band { fill: var(--surface); }
  .strip__ticks { position: relative; height: 1.2rem; }
  .strip__ticks .tick { top: 0.1rem; transform: translateX(-50%); }
  .strip__ends { display: flex; justify-content: space-between; align-items: baseline; gap: 1rem; font-size: var(--fs-chart); color: var(--ink-2); }
  .strip__xt { margin: 0; flex: 1; }
  @media (max-width: 599.98px) { .strip__ends { flex-wrap: wrap; } .strip__xt { order: 3; flex-basis: 100%; } }
</style>
