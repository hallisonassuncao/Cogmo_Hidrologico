import { useEffect, useRef, useState } from 'react';
import { api, isMock } from './api.js';
import Chart from './Chart.jsx';
import Gauge from './Gauge.jsx';
import { fmtUtc, METRICS, nf } from './format.js';

const WINDOWS = [12, 24, 48];

function useAsync(fn, deps) {
  const [state, setState] = useState({ status: 'loading' });
  const [n, setN] = useState(0);
  useEffect(() => {
    let live = true;
    setState({ status: 'loading' });
    fn().then((data) => live && setState({ status: 'ok', data }))
      .catch((e) => live && setState({ status: 'error', error: e.message }));
    return () => { live = false; };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [...deps, n]);
  return [state, () => setN((x) => x + 1)];
}

function ErrorBox({ message, onRetry }) {
  return (
    <div className="state" role="alert">
      <p className="state-title">Não foi possível carregar os dados</p>
      <p>{message}</p>
      <button className="btn" onClick={onRetry}>Tentar novamente</button>
    </div>
  );
}

function Reading({ kind, reading }) {
  const info = METRICS[kind];
  return (
    <div className={`reading reading-${kind}`}>
      <h3>{info.label}</h3>
      {reading ? (
        <>
          <p className="value">{nf(reading.value)}<span>{reading.unit}</span></p>
          <p className="when">Última leitura em {fmtUtc(reading.observed_at)}</p>
        </>
      ) : <p className="when">Esta estação ainda não tem leituras.</p>}
    </div>
  );
}

function Tabs({ metric, setMetric }) {
  const keys = Object.keys(METRICS);
  const refs = useRef({});
  const onKey = (e) => {
    const i = keys.indexOf(metric);
    const next = e.key === 'ArrowRight' ? keys[(i + 1) % keys.length] : e.key === 'ArrowLeft' ? keys[(i + keys.length - 1) % keys.length] : null;
    if (next) { e.preventDefault(); setMetric(next); refs.current[next]?.focus(); }
  };
  return (
    <div className="tabs" role="tablist" aria-label="Métrica do gráfico" onKeyDown={onKey}>
      {keys.map((k) => (
        <button key={k} ref={(el) => (refs.current[k] = el)} role="tab" id={`tab-${k}`} aria-selected={metric === k}
          aria-controls="panel-chart" tabIndex={metric === k ? 0 : -1} onClick={() => setMetric(k)}>
          {METRICS[k].short}
        </button>
      ))}
    </div>
  );
}

export default function App() {
  const [stations, retryStations] = useAsync(() => api.stations(), []);
  const [stationId, setStationId] = useState(null);
  const [metric, setMetric] = useState('level');
  const [hours, setHours] = useState(24);

  useEffect(() => {
    if (stations.status === 'ok' && !stationId && stations.data.length) setStationId(stations.data[0].id);
  }, [stations, stationId]);

  const [summary, retrySummary] = useAsync(() => (stationId ? api.summary(stationId) : Promise.resolve(null)), [stationId]);
  const [series, retrySeries] = useAsync(() => (stationId ? api.series(stationId, metric, hours) : Promise.resolve(null)), [stationId, metric, hours]);

  const current = stations.status === 'ok' ? stations.data.find((s) => s.id === stationId) : null;

  return (
    <div className="app">
      <div className="notice" role="note">
        <strong>Dados simulados.</strong> As estações e leituras são fictícias, não descrevem rios reais e não servem para alertas ou decisões.
        {isMock && ' Modo mock ativo.'}
      </div>

      <div className="shell">
        <aside className="rail">
          <div className="brand">
            <svg viewBox="0 0 32 32" width="34" height="34" aria-hidden="true">
              <rect width="32" height="32" rx="9" fill="var(--ink)" />
              <path d="M4 18c4-5 8 5 12 0s8 5 12 0v10H4z" fill="#2AA3B1" /><path d="M4 12c4-5 8 5 12 0s8 5 12 0" fill="none" stroke="#9ED8DF" strokeWidth="2" />
            </svg>
            <div><p className="brand-name">Monitor hidrológico</p><p className="brand-sub">Cogmo Technology</p></div>
          </div>

          <h2 className="rail-title">Estações</h2>
          {stations.status === 'loading' && <ul className="stations">{[0, 1, 2].map((i) => <li key={i} className="skeleton sk-station" />)}</ul>}
          {stations.status === 'error' && <ErrorBox message={stations.error} onRetry={retryStations} />}
          {stations.status === 'ok' && (
            <ul className="stations">
              {stations.data.map((s) => (
                <li key={s.id}>
                  <button className="station" aria-current={s.id === stationId ? 'true' : undefined} onClick={() => setStationId(s.id)}>
                    <span className="station-name">{s.name}</span>
                    <span className="station-river">{s.river}</span>
                  </button>
                </li>
              ))}
            </ul>
          )}
        </aside>

        <main>
          {stations.status === 'ok' && stations.data.length === 0 && (
            <div className="state"><p className="state-title">Nenhuma estação cadastrada</p><p>Rode o seed e a carga de dados no backend e atualize a página.</p></div>
          )}

          {current && (
            <>
              <header className="head">
                <h1>{current.name}</h1>
                <p>{current.river}, município de {current.municipality}</p>
              </header>

              <section className="now" aria-label="Leituras mais recentes">
                <div className="gauge-card">
                  <Gauge level={summary.status === 'ok' ? summary.data?.latest.level?.value ?? null : null} />
                  <p className="gauge-cap">Escala de 0 a 2,5 m</p>
                </div>
                <div className="readings">
                  {(summary.status === 'loading' || (summary.status === 'ok' && !summary.data)) && <><div className="reading skeleton sk-reading" /><div className="reading skeleton sk-reading" /></>}
                  {summary.status === 'error' && <ErrorBox message={summary.error} onRetry={retrySummary} />}
                  {summary.status === 'ok' && summary.data && <><Reading kind="level" reading={summary.data.latest.level} /><Reading kind="rain" reading={summary.data.latest.rain} /></>}
                </div>
              </section>

              <section className="panel" aria-label="Histórico">
                <div className="panel-head">
                  <div>
                    <h2>Histórico</h2>
                    <p className="panel-sub">{METRICS[metric].label} em {METRICS[metric].unit}, horários em UTC</p>
                  </div>
                  <div className="controls">
                    <Tabs metric={metric} setMetric={setMetric} />
                    <div className="seg" role="group" aria-label="Janela de tempo">
                      {WINDOWS.map((h) => (
                        <button key={h} aria-pressed={hours === h} onClick={() => setHours(h)}>{h} h</button>
                      ))}
                    </div>
                  </div>
                </div>

                <div id="panel-chart" role="tabpanel" aria-labelledby={`tab-${metric}`} aria-busy={series.status === 'loading'} className="chart-area">
                  {(series.status === 'loading' || (series.status === 'ok' && !series.data)) && <div className="skeleton sk-chart" role="status" aria-label="Carregando gráfico" />}
                  {series.status === 'error' && <ErrorBox message={series.error} onRetry={retrySeries} />}
                  {series.status === 'ok' && series.data && series.data.points.length === 0 && (
                    <div className="state">
                      <p className="state-title">Sem leituras nas últimas {hours} horas</p>
                      <p>Tente uma janela maior ou gere novos dados no backend com <code>python scripts/seed.py</code>.</p>
                      {hours < 48 && <button className="btn" onClick={() => setHours(48)}>Ver 48 horas</button>}
                    </div>
                  )}
                  {series.status === 'ok' && series.data && series.data.points.length > 0 && <Chart series={series.data} metric={metric} />}
                </div>

                {series.status === 'ok' && series.data?.points.length > 0 && (
                  <details className="table-details">
                    <summary>Ver as {series.data.points.length} leituras em tabela</summary>
                    <div className="table-wrap">
                      <table>
                        <caption className="sr-only">Leituras de {METRICS[metric].label.toLowerCase()}</caption>
                        <thead><tr><th scope="col">Horário (UTC)</th><th scope="col">Valor ({series.data.unit})</th></tr></thead>
                        <tbody>
                          {[...series.data.points].reverse().map((p) => (
                            <tr key={p.observed_at}><td>{fmtUtc(p.observed_at)}</td><td>{nf(p.value)}</td></tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                  </details>
                )}
              </section>
            </>
          )}
        </main>
      </div>
    </div>
  );
}
