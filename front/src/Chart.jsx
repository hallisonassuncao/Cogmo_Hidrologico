import { useEffect, useId, useRef, useState } from 'react';
import { fmtHour, fmtLocal, fmtUtc, METRICS, nf } from './format.js';

const HOUR = 3600000;
const GAP = 90 * 60000; // acima disso, a linha é interrompida (lacunas não são inventadas)

function useWidth(ref) {
  const [w, setW] = useState(720);
  useEffect(() => {
    const ro = new ResizeObserver(([e]) => setW(Math.max(300, e.contentRect.width)));
    ro.observe(ref.current);
    return () => ro.disconnect();
  }, [ref]);
  return w;
}

export default function Chart({ series, metric }) {
  const wrap = useRef(null);
  const w = useWidth(wrap);
  const uid = useId().replace(/:/g, '');
  const [idx, setIdx] = useState(null);

  const { points, unit } = series;
  const info = METRICS[metric];
  const H = 334, m = { l: 54, r: 16, t: 30, b: 36 };
  const iw = w - m.l - m.r, ih = H - m.t - m.b;
  const t0 = +new Date(series.start), t1 = +new Date(series.end);
  const X = (t) => m.l + ((t - t0) / (t1 - t0)) * iw;

  const vals = points.map((p) => p.value);
  let lo, hi;
  if (metric === 'rain') {
    lo = 0; hi = Math.max(2, 2 * Math.ceil(Math.max(...vals) / 2));
  } else {
    const mn = Math.min(...vals), mx = Math.max(...vals), pad = Math.max(0.1, (mx - mn) * 0.35);
    lo = Math.floor((mn - pad) * 10) / 10; hi = Math.ceil((mx + pad) * 10) / 10;
  }
  const Y = (v) => m.t + ih - ((v - lo) / (hi - lo)) * ih;
  const yTicks = Array.from({ length: 5 }, (_, i) => lo + ((hi - lo) * i) / 4);

  const step = series.hours <= 12 ? 2 : series.hours <= 24 ? 4 : 8;
  const xTicks = [];
  for (let t = Math.ceil(t0 / (step * HOUR)) * step * HOUR; t <= t1; t += step * HOUR) xTicks.push(t);

  // segmentos contínuos (quebra em lacunas)
  const segs = [];
  points.forEach((p, i) => {
    const t = +new Date(p.observed_at);
    const prev = points[i - 1];
    if (!prev || t - +new Date(prev.observed_at) > GAP) segs.push([]);
    segs.at(-1).push([X(t), Y(p.value)]);
  });
  const base = Y(lo);
  const line = (s) => s.map(([x, y], i) => `${i ? 'L' : 'M'}${x.toFixed(1)} ${y.toFixed(1)}`).join(' ');
  const area = (s) => `${line(s)} L${s.at(-1)[0].toFixed(1)} ${base} L${s[0][0].toFixed(1)} ${base} Z`;

  const barW = Math.max(3, Math.min(18, (iw / series.hours) * 0.62));
  const pick = (e) => {
    const x = e.clientX - e.currentTarget.getBoundingClientRect().left;
    let best = 0, d = Infinity;
    points.forEach((p, i) => {
      const dx = Math.abs(X(+new Date(p.observed_at)) - x);
      if (dx < d) { d = dx; best = i; }
    });
    setIdx(best);
  };
  const onKey = (e) => {
    if (e.key === 'ArrowLeft') { e.preventDefault(); setIdx((i) => Math.max(0, (i ?? points.length) - 1)); }
    if (e.key === 'ArrowRight') { e.preventDefault(); setIdx((i) => Math.min(points.length - 1, (i ?? -1) + 1)); }
    if (e.key === 'Escape') setIdx(null);
  };

  const sel = idx != null ? points[Math.min(idx, points.length - 1)] : null;
  const selX = sel ? X(+new Date(sel.observed_at)) : 0;
  const color = metric === 'rain' ? 'var(--rain)' : 'var(--river)';

  return (
    <div className="chart" ref={wrap}>
      <svg width={w} height={H} tabIndex={0} role="group" onKeyDown={onKey}
        onPointerMove={pick} onPointerDown={pick} onPointerLeave={() => setIdx(null)} onBlur={() => setIdx(null)}
        aria-label={`Gráfico de ${info.label.toLowerCase()} em ${unit}, últimas ${series.hours} horas. Use as setas para percorrer as leituras.`}>
        <defs>
          <linearGradient id={`g${uid}`} x1="0" y1="0" x2="0" y2="1">
            <stop offset="0" stopColor={color} stopOpacity=".32" /><stop offset="1" stopColor={color} stopOpacity=".02" />
          </linearGradient>
        </defs>
        {yTicks.map((v) => (
          <g key={v}>
            <line x1={m.l} x2={w - m.r} y1={Y(v)} y2={Y(v)} className="grid" />
            <text x={m.l - 10} y={Y(v) + 4} textAnchor="end" className="axis">{nf(v, metric === 'rain' ? 1 : 2)}</text>
          </g>
        ))}
        {xTicks.map((t) => (
          <g key={t}>
            <line x1={X(t)} x2={X(t)} y1={base} y2={base + 5} className="tick" />
            <text x={X(t)} y={base + 20} textAnchor="middle" className="axis">{fmtHour(t)}</text>
          </g>
        ))}
        <text x={m.l - 10} y={m.t - 16} textAnchor="end" className="unit">{unit}</text>
        <text x={w - m.r} y={H - 2} textAnchor="end" className="unit">horário em UTC</text>

        {metric === 'level' && segs.map((s, i) => (
          <g key={i}>
            {s.length > 1 && <path d={area(s)} fill={`url(#g${uid})`} />}
            {s.length > 1 ? <path d={line(s)} fill="none" stroke={color} strokeWidth="2.5" strokeLinejoin="round" strokeLinecap="round" />
              : <circle cx={s[0][0]} cy={s[0][1]} r="3.5" fill={color} />}
          </g>
        ))}
        {metric === 'rain' && points.map((p) => {
          const x = X(+new Date(p.observed_at));
          return p.value > 0 ? <rect key={p.observed_at} x={x - barW / 2} y={Y(p.value)} width={barW} height={base - Y(p.value)} rx="2" fill={color} /> : null;
        })}
        {metric === 'rain' && <line x1={m.l} x2={w - m.r} y1={base} y2={base} className="baseline" />}

        {sel && (
          <g>
            <line x1={selX} x2={selX} y1={m.t} y2={base} className="cursor" />
            <circle cx={selX} cy={Y(sel.value)} r="5" fill="var(--panel)" stroke={color} strokeWidth="2.5" />
          </g>
        )}
      </svg>

      {sel && (
        <div className="tip" style={{ left: Math.min(Math.max(selX, 84), w - 84) }}>
          <strong>{nf(sel.value)} {unit}</strong>
          <span>{fmtUtc(sel.observed_at)}</span>
          <span className="tip-local">{fmtLocal(sel.observed_at)} no seu fuso</span>
        </div>
      )}
      <p className="sr-only" aria-live="polite">
        {sel ? `${nf(sel.value)} ${unit} em ${fmtUtc(sel.observed_at)}` : ''}
      </p>
    </div>
  );
}
