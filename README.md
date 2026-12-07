# Sistema de Monitoramento Hidrológico — Desafio COGMO (Python + Django)

API REST didática que expõe **estações fictícias** e **observações sintéticas** de nível de rio (m) e chuva (mm/h).
Versão em **Python + Django REST Framework** do desafio originalmente proposto em Node.js/Express/SQLite.

> ⚠️ **Dados simulados.** Nada aqui descreve rios reais nem pode embasar alertas ou decisões.
> Toda resposta da API traz `"simulated": true` e um `disclaimer`.

## Funcionalidades

- `scripts/seed.py`: adaptação do `seed.js` para Python puro; gera `data/stations.csv` e `data/observations.csv`.
- Comando `load_observations`: carrega os CSVs no SQLite **sem duplicar linhas** (pode ser executado várias vezes).
- API REST com listagem, resumo e série histórica (janela de 1 a 72 horas).
- Documentação interativa com **drf-spectacular** (Swagger UI e Redoc).
- Validação de estação/métrica/janela, erros HTTP padronizados, horários em UTC (ISO 8601), sem preencher lacunas.

## Estrutura

```
cogmo_hidrologico/
├── config/                 # settings, urls, wsgi/asgi
├── monitoring/             # app principal
│   ├── models.py           # Station, Observation
│   ├── services.py         # regras de negócio e carga de CSV
│   ├── serializers.py      # validação de entrada e formato de resposta
│   ├── views.py / urls.py  # rotas (controllers)
│   ├── exceptions.py       # formato padrão de erro
│   ├── migrations/         # scripts de migração
│   ├── management/commands/load_observations.py
│   └── tests.py
├── scripts/seed.py         # seed.js adaptado -> CSV
├── data/                   # stations.csv e observations.csv gerados
├── docs/MER_DER.md         # modelo de dados (MER + DER)
├── requirements.txt
└── manage.py
```

## Como executar

Requisitos: Python 3.10+.

```bash
# 1. Criar e ativar o ambiente virtual
python -m venv .venv
source .venv/bin/activate        # Linux/macOS
.venv\Scripts\activate           # Windows

# 2. Instalar os pacotes
pip install -r requirements.txt

# 3. Gerar os dados sintéticos em CSV
python scripts/seed.py

# 4. Criar o banco (migrações) e carregar os dados
python manage.py migrate
python manage.py load_observations

# 5. Subir o servidor
python manage.py runserver
```

API em `http://localhost:8000/api/` · Swagger: `http://localhost:8000/api/docs/` ·
Redoc: `http://localhost:8000/api/redoc/` · Schema OpenAPI: `http://localhost:8000/api/schema/`.

Testes: `python manage.py test`

Configuração opcional por variáveis de ambiente (ver `.env.example`): `DJANGO_SECRET_KEY`, `DJANGO_DEBUG`,
`DJANGO_ALLOWED_HOSTS`, `CORS_ALLOWED_ORIGINS`. Os padrões já funcionam localmente.

> A janela de consulta é relativa ao **instante atual**. Se o seed foi gerado há mais de 72 h, as séries virão vazias:
> rode `python scripts/seed.py` e `python manage.py load_observations` novamente (nada é duplicado).
> Para um CSV reproduzível: `python scripts/seed.py --end 2026-12-07T10:00:00Z`.

## Contrato da API

| Método | Rota | Descrição |
|---|---|---|
| GET | `/api/stations` | Lista as estações |
| GET | `/api/stations/{id}/summary` | Local e últimas leituras de nível e chuva |
| GET | `/api/stations/{id}/series?metric=level&hours=24` | Histórico de nível (m) |
| GET | `/api/stations/{id}/series?metric=rain&hours=24` | Histórico de chuva (mm/h) |

Parâmetros de `series`: `metric` (obrigatório: `level` ou `rain`) e `hours` (1 a 72, padrão 24).

### Exemplos

```http
GET /api/stations/EST-02/summary
```
```json
{
  "simulated": true,
  "disclaimer": "Dados simulados para fins didáticos. ...",
  "station": {"id": "EST-02", "name": "Estação Vale Verde", "river": "Rio Verde", "municipality": "Vale Verde"},
  "latest": {
    "level": {"value": 1.31, "unit": "m", "observed_at": "2026-12-07T11:00:00Z"},
    "rain":  {"value": 0.0,  "unit": "mm/h", "observed_at": "2026-12-07T11:00:00Z"}
  }
}
```

```http
GET /api/stations/EST-01/series?metric=rain&hours=6
```
```json
{
  "simulated": true, "disclaimer": "...",
  "station_id": "EST-01", "metric": "rain", "unit": "mm/h", "hours": 6,
  "start": "2026-12-07T05:54:20Z", "end": "2026-12-07T11:54:20Z", "count": 6,
  "points": [{"observed_at": "2026-12-07T06:00:00Z", "value": 0.0}, "..."]
}
```

### Erros

| Situação | HTTP |
|---|---|
| Estação inexistente | 404 |
| `metric` ausente/inválida, `hours` fora de 1–72 ou não numérico | 400 |
| Estação sem leituras na janela | 200 com `points: []` (lacunas **não** são inventadas) |

```json
{"simulated": true, "disclaimer": "...",
 "error": {"status": 400, "code": "invalid", "message": "Parâmetros inválidos.",
           "details": {"metric": ["\"wind\" não é uma escolha válida."]}}}
```

## Modelo de dados

Detalhes (MER + DER, regras de integridade) em [`docs/MER_DER.md`](docs/MER_DER.md).

```mermaid
erDiagram
    STATION ||--o{ OBSERVATION : registra
    STATION { varchar id PK  varchar name  varchar river  varchar municipality }
    OBSERVATION { bigint id PK  varchar station_id FK  varchar metric  datetime observed_at  float value  varchar unit  varchar source }
```

## Decisões de projeto

- **SQLite** (como no desafio original), via ORM do Django — consultas sempre parametrizadas.
- **Seed repetível:** `UNIQUE (station, metric, observed_at)` + `bulk_create(ignore_conflicts=True)`.
- **Camadas:** views finas → `services.py` (regras e consultas) → models; serializers validam a entrada.
- **UTC e unidades:** `TIME_ZONE = "UTC"`; a unidade é definida pela métrica (`level`→`m`, `rain`→`mm/h`).
- **CORS** liberado para `localhost:5173`, para integrar o frontend React (`VITE_API_MODE=real`).
- Fora do escopo: previsão por IA, autenticação, sensores reais, deploy.
