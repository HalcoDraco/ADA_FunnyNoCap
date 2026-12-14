// client:near — hydrate an island when it comes within `margin` viewport heights of the screen (D8, D8a).
// IntersectionObserver with root: document (rootMargin is honoured in a cross-origin iframe; with the
// implicit root it is ignored) plus a scroll/resize fallback. V1 lesson: validation/W3_G2.md I3.
// Usage: <Chart client:near />  or  client:near={{ margin: 1 }}  (viewport heights; '300px' also accepted).
import type { ClientDirective } from 'astro';

/** Parse the margin option: a number of viewport heights, or a "NNNpx" string. Anything else -> 0.5 (I3 I-3). */
function parseMargin(v: unknown): number {
  const raw = typeof v === 'object' && v ? (v as { margin?: unknown }).margin : undefined;
  const n =
    typeof raw === 'string' && raw.trim().endsWith('px')
      ? parseFloat(raw) / (innerHeight || document.documentElement.clientHeight || 800)
      : Number(raw);
  return Number.isFinite(n) && n >= 0 && raw != null ? n : 0.5;
}

const near: ClientDirective = (load, opts, el) => {
  const margin = parseMargin(opts.value);
  // An island wrapper (<astro-island>) has display: contents, so observe its children (or its parent).
  const targets = (): Element[] => (el.children.length ? Array.from(el.children) : [el.parentElement ?? el]);
  let done = false;
  let io: IntersectionObserver | undefined;
  const stop = () => {
    io?.disconnect();
    removeEventListener('scroll', check);
    removeEventListener('resize', check);
  };
  const go = async () => {
    if (done) return;
    done = true;
    stop();
    const hydrate = await load();
    await hydrate();
  };
  function check() {
    const h = innerHeight || document.documentElement.clientHeight;
    for (const t of targets()) {
      const r = t.getBoundingClientRect();
      if (r.bottom > -h * margin && r.top < h * (1 + margin)) return void go();
    }
  }
  try {
    io = new IntersectionObserver(
      (es) => {
        if (es.some((e) => e.isIntersecting)) go();
      },
      { root: document, rootMargin: `${Math.round(margin * 100)}% 0px` },
    );
    targets().forEach((t) => io!.observe(t));
  } catch {
    /* old engines: scroll fallback only */
  }
  addEventListener('scroll', check, { passive: true });
  addEventListener('resize', check);
  check();
};
export default near;
