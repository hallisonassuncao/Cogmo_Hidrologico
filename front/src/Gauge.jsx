import { nf } from './format.js';

// Régua limnimétrica: escala fixa de 0 a 2,5 m
const MAX = 2.5, TOP = 22, H = 264, X = 46, W = 46;

export default function Gauge({ level }) {
  const ratio = level == null ? 0 : Math.min(Math.max(level / MAX, 0), 1);
  const surface = TOP + H - ratio * H;
  const ticks = Array.from({ length: 26 }, (_, i) => i);
  const wave = `M${X} 0 q${W / 8} -5 ${W / 4} 0 t${W / 4} 0 t${W / 4} 0 t${W / 4} 0`;

  return (
    <svg className="gauge" viewBox="0 0 150 310" role="img"
      aria-label={level == null ? 'Régua sem leitura' : `Régua limnimétrica: nível de ${nf(level)} metros em escala de 0 a 2,5 metros`}>
      <defs>
        <clipPath id="tube"><rect x={X} y={TOP} width={W} height={H} rx="6" /></clipPath>
        <linearGradient id="water" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#2AA3B1" /><stop offset="1" stopColor="#0B5560" />
        </linearGradient>
      </defs>
      <rect x={X} y={TOP} width={W} height={H} rx="6" fill="var(--panel)" stroke="var(--ink)" strokeWidth="1.5" />
      <g clipPath="url(#tube)">
        <g className="water" style={{ transform: `translateY(${surface}px)` }}>
          <rect x={X} y="0" width={W} height="320" fill="url(#water)" />
          <path d={wave} fill="url(#water)" />
        </g>
      </g>
      <rect x={X} y={TOP} width={W} height={H} rx="6" fill="none" stroke="var(--ink)" strokeWidth="1.5" />
      {ticks.map((i) => {
        const y = TOP + H - (i / 25) * H;
        const major = i % 5 === 0;
        return (
          <g key={i}>
            <line x1={X + W} x2={X + W + (major ? 14 : 7)} y1={y} y2={y} stroke="var(--ink)" strokeWidth={major ? 1.4 : 1} />
            {major && <text x={X + W + 19} y={y + 4} className="gauge-label">{nf(i / 10, 1)} m</text>}
          </g>
        );
      })}
      {level != null && (
        <g className="flag" style={{ transform: `translateY(${surface}px)` }}>
          <path d={`M${X - 4} 0 l-14 -8 v16 z`} fill="var(--ink)" />
          <line x1={X - 4} x2={X + W} y1="0" y2="0" stroke="var(--ink)" strokeWidth="1.5" strokeDasharray="3 3" />
        </g>
      )}
    </svg>
  );
}
