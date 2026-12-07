export const nf = (v, d = 2) =>
  Number(v).toLocaleString('pt-BR', { minimumFractionDigits: d, maximumFractionDigits: d });

const dt = new Intl.DateTimeFormat('pt-BR', {
  timeZone: 'UTC', day: '2-digit', month: '2-digit', hour: '2-digit', minute: '2-digit', hour12: false,
});
export const fmtUtc = (iso) => `${dt.format(new Date(iso)).replace(',', '')} UTC`;

const hm = new Intl.DateTimeFormat('pt-BR', { timeZone: 'UTC', hour: '2-digit', minute: '2-digit', hour12: false });
export const fmtHour = (t) => hm.format(new Date(t));

const local = new Intl.DateTimeFormat('pt-BR', { hour: '2-digit', minute: '2-digit', hour12: false });
export const fmtLocal = (iso) => local.format(new Date(iso));

export const METRICS = {
  level: { label: 'Nível do rio', short: 'Nível', unit: 'm', digits: 2 },
  rain: { label: 'Chuva', short: 'Chuva', unit: 'mm/h', digits: 2 },
};
