// Cliente da API. VITE_API_MODE=mock usa dados locais; ?cenario=espera|erro|vazio demonstra os estados.
const MODE = import.meta.env.VITE_API_MODE || 'real';
const BASE = (import.meta.env.VITE_API_URL || '').replace(/\/$/, '');
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const cenario = () => new URLSearchParams(window.location.search).get('cenario') || 'normal';

export const isMock = MODE === 'mock';

async function http(path) {
  let res;
  try {
    res = await fetch(BASE + path);
  } catch {
    throw new Error('Não foi possível conectar à API. Confira se o servidor Django está rodando em http://localhost:8000.');
  }
  const body = await res.json().catch(() => null);
  if (!res.ok) throw new Error(body?.error?.message || `A API respondeu com erro ${res.status}.`);
  return body;
}

/* ---------- mock (mesma fórmula do seed) ---------- */
const MOCK_STATIONS = [
  { id: 'EST-01', name: 'Estação Aurora', river: 'Rio Aurora', municipality: 'Vila Aurora' },
  { id: 'EST-02', name: 'Estação Vale Verde', river: 'Rio Verde', municipality: 'Vale Verde' },
  { id: 'EST-03', name: 'Estação Campo Alto', river: 'Rio do Campo', municipality: 'Campo Alto' },
];

function mockPoints(id, metric) {
  const si = MOCK_STATIONS.findIndex((s) => s.id === id);
  const end = Math.floor(Date.now() / 3600000) * 3600000;
  const pts = [];
  for (let i = 0; i <= 72; i++) {
    if (si === 1 && metric === 'level' && i > 40 && i < 44) continue; // lacuna de demonstração
    const value = metric === 'level'
      ? 1.05 + si * 0.24 + 0.08 * Math.sin(i / 5 + si)
      : (i + si * 7) % 17 < 3 ? 0.4 + ((i + si) % 4) * 0.35 : 0;
    pts.push({ observed_at: new Date(end - (72 - i) * 3600000).toISOString(), value: +value.toFixed(2) });
  }
  return pts;
}

async function mockGate() {
  const c = cenario();
  await sleep(c === 'espera' ? 3500 : 350);
  if (c === 'erro') throw new Error('Falha simulada: a API não respondeu como esperado.');
  return c;
}

const mock = {
  async stations() { await mockGate(); return MOCK_STATIONS; },
  async summary(id) {
    await mockGate();
    const station = MOCK_STATIONS.find((s) => s.id === id);
    const last = (m) => {
      const p = mockPoints(id, m).at(-1);
      return { value: p.value, unit: m === 'level' ? 'm' : 'mm/h', observed_at: p.observed_at };
    };
    return { station, latest: { level: last('level'), rain: last('rain') } };
  },
  async series(id, metric, hours) {
    const c = await mockGate();
    const end = Date.now();
    const start = end - hours * 3600000;
    const points = c === 'vazio' ? [] : mockPoints(id, metric).filter((p) => +new Date(p.observed_at) >= start);
    return { metric, unit: metric === 'level' ? 'm' : 'mm/h', hours, start: new Date(start).toISOString(), end: new Date(end).toISOString(), points };
  },
};

/* ---------- API real (contrato do backend Django) ---------- */
const real = {
  stations: async () => (await http('/api/stations')).data,
  summary: async (id) => {
    const b = await http(`/api/stations/${encodeURIComponent(id)}/summary`);
    return { station: b.station, latest: b.latest };
  },
  series: (id, metric, hours) => http(`/api/stations/${encodeURIComponent(id)}/series?metric=${metric}&hours=${hours}`),
};

export const api = isMock ? mock : real;
