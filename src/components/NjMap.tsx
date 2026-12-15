// New Jersey county map (React island, Session 3) on the service areas hub.
//
// Server output: the same <svg> the static hub had: its title, 21 county links (each with its
// <title> and aria-label), the 21 labels and the home-base star, so every county link is plain
// HTML and the map reads without JavaScript. The readout card under the map is empty in the
// server HTML and only fills in the browser.
//
// Once hydrated: hovering or focusing a county lights it, dims the rest and shows a readout card
// (county, region, the region's number, a link to the county page). On touch, the first tap on a
// county shows its card and a second tap (or the card's link) opens the page; a mouse click or
// Enter opens it straight away.
import { Fragment, useRef, useState } from 'react';
import type { MapProps } from '../lib/inner';

interface Phone { tel: string; display: string }
interface Props extends MapProps { phones: { north: Phone; south: Phone }; regionNames: Record<string, string> }

export default function NjMap({ viewBox, width, height, title, titleId, counties, labels, hq, phones, regionNames }: Props) {
  const [active, setActive] = useState<string | null>(null);
  const [pinned, setPinned] = useState(false);
  const pointer = useRef('mouse');
  const touchAt = useRef(0);   // a tap focuses the link first: that focus must not count as the first tap
  const c = counties.find((x) => x.slug === active) || null;
  const phone = c && (c.region === 'north' ? phones.north : phones.south);

  const enter = (slug: string) => { if (!pinned) setActive(slug); };
  const leave = () => { if (!pinned) setActive(null); };
  const click = (e: React.MouseEvent, slug: string) => {
    if (pointer.current !== 'mouse' && performance.now() - touchAt.current < 800 && active !== slug) { e.preventDefault(); setActive(slug); setPinned(true); }
  };

  return (
    <div className={`nj-island${c ? ' has-active' : ''}`}>
      <svg viewBox={viewBox} width={width} height={height} role="group" aria-labelledby={titleId} onPointerLeave={leave}>
        <title id={titleId}>{title}</title>{'\n'}
        {counties.map((x) => (
          <a key={x.slug} className={`nj-county r-${x.region}${x.slug === active ? ' is-active' : ''}`} href={x.href} aria-label={x.label} data-county={x.slug}
            onPointerDown={(e) => { pointer.current = e.pointerType; if (e.pointerType !== 'mouse') touchAt.current = performance.now(); }}
            onPointerEnter={(e) => { if (e.pointerType === 'mouse') enter(x.slug); }}
            onFocus={() => { if (performance.now() - touchAt.current < 800) return; setPinned(false); setActive(x.slug); }}
            onBlur={() => { if (!pinned) setActive(null); }}
            onClick={(e) => click(e, x.slug)}>
            <title>{x.label}</title><path d={x.d} />
          </a>
        )).flatMap((el) => [el, '\n'])}
        <g className="nj-labels" aria-hidden="true">
          {'\n'}{labels.map((l) => (
            <Fragment key={l.county}><text x={l.x} y={l.y} textAnchor={l.anchor} className={`nj-label ${l.cls}${l.county === active ? ' is-active' : ''}`} data-county={l.county}>{l.text}</text>{'\n'}</Fragment>
          ))}
        </g>
        <g className="nj-hq" aria-hidden="true" dangerouslySetInnerHTML={{ __html: hq }} />
      </svg>
      <div className={`nj-readout${c ? ' is-on' : ''}`} aria-hidden={c ? undefined : true}>
        {c && phone && (
          <>
            <span className={`sw r-${c.region}`} aria-hidden="true"></span>
            <span className="nj-r-name">{c.label.split(':')[0]}</span>
            <span className="nj-r-meta">{regionNames[c.region]} · <a href={`tel:${phone.tel}`}>{phone.display}</a></span>
            <a className="nj-r-go" href={c.href}>See {c.label.split(':')[0]} <span aria-hidden="true">→</span></a>
            {pinned && <button type="button" className="nj-r-close" aria-label="Close" onClick={() => { setPinned(false); setActive(null); }}>×</button>}
          </>
        )}
      </div>
    </div>
  );
}
