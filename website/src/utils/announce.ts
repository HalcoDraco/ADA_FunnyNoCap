// One polite live region per island (R5 G3). Clear, then set 60 ms later (v1 base.js:93). Never for scroll steps.
const timers = new WeakMap<HTMLElement, number>();
export function announce(region: HTMLElement | undefined | null, text: string): void {
  if (!region) return;
  region.textContent = '';
  clearTimeout(timers.get(region));
  timers.set(region, window.setTimeout(() => { region.textContent = text; }, 60));
}
