// Before / after slider (React island, Session 2). Home uses it for the Why photo card and the two
// Before & After cards; Session 3 reuses it on the Before & After and Gallery pages.
//
// Server output: both photos as real <img> elements with their alt text, the Before and After
// labels, and the divider at `start` percent, so the pair reads with JavaScript off. Once hydrated:
// drag anywhere on the photo (vertical page scroll still works on touch), or focus the slider and
// use the arrow keys, Home and End. It wipes once when it scrolls into view (`wipe`), never under
// prefers-reduced-motion and never after the visitor has touched it.
import { useEffect, useRef, useState } from 'react';

interface Img { src: string; srcSet?: string; alt: string; width: number; height: number }
interface Props {
  before: Img;
  after: Img;
  start?: number;          // percent of the width showing "Before"
  wipe?: 'sweep' | 'reveal-after' | 'none';
  label: string;           // accessible name for the slider
  className?: string;
  sizes?: string;
  knob?: string;           // the knob's glyph as text (the Before & After page keeps today's "◀▶"); default an icon
}

// Keyframes as [time 0..1, position %]
const PATHS: Record<string, Array<[number, number]>> = {
  sweep: [[0, 50], [0.36, 88], [0.74, 14], [1, 50]],
  'reveal-after': [[0, 50], [0.45, 6], [0.62, 6], [1, 50]],
};
const ease = (t: number) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);

export default function BeforeAfter({ before, after, start = 50, wipe = 'sweep', label, className = '', sizes, knob }: Props) {
  const [pos, setPos] = useState(start);
  const [ready, setReady] = useState(false);
  const box = useRef<HTMLDivElement>(null);
  const touched = useRef(false);
  const raf = useRef(0);

  useEffect(() => {
    setReady(true);
    const el = box.current;
    if (!el || wipe === 'none') return;
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    const path = PATHS[wipe];
    const io = new IntersectionObserver((entries) => {
      if (!entries.some((e) => e.isIntersecting)) return;
      io.disconnect();
      const dur = wipe === 'sweep' ? 1900 : 1500;
      const t0 = performance.now() + 250;
      const step = (now: number) => {
        if (touched.current) return;
        const t = Math.min(1, Math.max(0, (now - t0) / dur));
        let i = 1;
        while (i < path.length - 1 && t > path[i][0]) i++;
        const [ta, pa] = path[i - 1], [tb, pb] = path[i];
        const k = ease((t - ta) / (tb - ta || 1));
        setPos(pa + (pb - pa) * k);
        if (t < 1) raf.current = requestAnimationFrame(step);
      };
      raf.current = requestAnimationFrame(step);
    }, { threshold: 0.45 });
    io.observe(el);
    return () => { io.disconnect(); cancelAnimationFrame(raf.current); };
  }, [wipe]);

  const stop = () => { touched.current = true; cancelAnimationFrame(raf.current); };
  const fromPointer = (x: number) => {
    const r = box.current!.getBoundingClientRect();
    setPos(Math.min(100, Math.max(0, ((x - r.left) / r.width) * 100)));
  };
  const down = (e: React.PointerEvent<HTMLDivElement>) => {
    if ((e.target as HTMLElement).closest('a, button')) return;
    stop();
    box.current!.setPointerCapture(e.pointerId);
    fromPointer(e.clientX);
  };
  const move = (e: React.PointerEvent<HTMLDivElement>) => {
    if (box.current!.hasPointerCapture(e.pointerId)) fromPointer(e.clientX);
  };

  const p = Math.round(pos * 10) / 10;
  // The divider position is a CSS variable set from here (no inline style in the server HTML;
  // home.css starts every slider at 50%).
  useEffect(() => { box.current?.style.setProperty('--pos', `${p}%`); }, [p]);
  return (
    <div
      ref={box}
      className={`ba-slider${ready ? ' is-ready' : ''} ${className}`.trim()}
      onPointerDown={ready ? down : undefined}
      onPointerMove={ready ? move : undefined}
    >
      <img className="ba-img ba-after" src={after.src} srcSet={after.srcSet} alt={after.alt} width={after.width} height={after.height} loading="lazy" decoding="async" sizes={sizes} />
      <div className="ba-clip">
        <img className="ba-img ba-before" src={before.src} srcSet={before.srcSet} alt={before.alt} width={before.width} height={before.height} loading="lazy" decoding="async" sizes={sizes} />
      </div>
      <span className="ba-line" aria-hidden="true"></span>
      <span className="ba-lb ba-lb-b">Before</span> <span className="ba-lb ba-lb-a">After</span>{' '}
      {/* The knob comes after the labels in the HTML (it is positioned, so the order is not visible):
          where it carries a text glyph, the page reads "Before After ◀▶" as it did before Session 3. */}
      <span className={`ba-knob${knob ? ' ba-knob-text' : ''}`} aria-hidden="true">
        {knob ? knob : <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.4" strokeLinecap="round" strokeLinejoin="round"><path d="M9 6l-6 6 6 6M15 6l6 6-6 6" /></svg>}
      </span>
      <input
        className="ba-range"
        type="range"
        min={0}
        max={100}
        step={1}
        value={Math.round(p)}
        disabled={!ready}
        aria-label={label}
        aria-valuetext={`${Math.round(p)}% before`}
        onChange={(e) => { stop(); setPos(+e.currentTarget.value); }}
      />
    </div>
  );
}
