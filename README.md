<<<<<<< HEAD
# Sistema de Monitoramento Hidrológico — Desafio COGMO (Python + Django)
=======
# Sistema de Monitoramento Hidrológico — Desafio COGMO 
>>>>>>> e8a5ff3160c371dba1cae3173ed8abbf8c68ef06

API REST didática que expõe **estações fictícias** e **observações sintéticas** de nível de rio (m) e chuva (mm/h).
Versão em **Python + Django REST Framework** do desafio originalmente proposto em Node.js/Express/SQLite.

> ⚠️ **Dados simulados.** Nada aqui descreve rios reais nem pode embasar alertas ou decisões.
> Toda resposta da API traz `"simulated": true` e um `disclaimer`.

## Início rápido

Com o backend já configurado (veja [Como executar](#como-executar)), suba os dois lados em terminais separados:

```powershell
# Terminal 1 — na raiz do projeto (onde está o manage.py)
python manage.py runserver

# Terminal 2 — front-end
cd front
npm install
npm run dev
```

Abra `http://localhost:5173`.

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
├── front/                  # painel React + Vite (veja front/README.md)
├── docs/MER_DER.md         # modelo de dados (MER + DER)
├── requirements.txt
└── manage.py
```

## Como executar

Requisitos: **Python 3.10+** e **Node 18+** (apenas para o front-end).
O projeto usa **dois terminais**: um para o backend (raiz do projeto, onde está o `manage.py`) e outro para o front (`front/`).

### Backend (Django) — Terminal 1

**Windows (PowerShell)**

```powershell
cd C:\caminho\para\cogmo_hidrologico        # pasta que contém manage.py
python -m venv .venv
.\.venv\Scripts\Activate.ps1                 # se bloquear: Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
pip install -r requirements.txt

python scripts/seed.py                         # gera data/stations.csv e data/observations.csv
python manage.py migrate                       # cria o banco SQLite
python manage.py load_observations             # carrega os CSVs (pode repetir, não duplica)
python manage.py runserver                     # http://localhost:8000
```

**Linux/macOS**

```bash
cd cogmo_hidrologico
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python scripts/seed.py
python manage.py migrate
python manage.py load_observations
python manage.py runserver
```

Links úteis: API `http://localhost:8000/api/` · Swagger `http://localhost:8000/api/docs/` ·
Redoc `http://localhost:8000/api/redoc/` · Schema OpenAPI `http://localhost:8000/api/schema/`.

Testes: `python manage.py test`

Configuração opcional por variáveis de ambiente (ver `.env.example`): `DJANGO_SECRET_KEY`, `DJANGO_DEBUG`,
`DJANGO_ALLOWED_HOSTS`, `CORS_ALLOWED_ORIGINS`. Os padrões já funcionam localmente.

### Front-end (React + Vite) — Terminal 2

Com o backend rodando, abra **outro terminal**:

```powershell
cd front
npm install
npm run dev                                    # http://localhost:5173
```

O Vite encaminha `/api` para `http://localhost:8000`. Detalhes, modo mock e estrutura em [`front/README.md`](front/README.md).

Modo mock (sem backend): `$env:VITE_API_MODE="mock"; npm run dev` (PowerShell) ou `VITE_API_MODE=mock npm run dev` (Linux/macOS).
Estados de demonstração no mock: `?cenario=espera`, `?cenario=erro`, `?cenario=vazio`.

> A janela de consulta é relativa ao **instante atual**. Se o seed foi gerado há mais de 72 h, as séries virão vazias:
> rode `python scripts/seed.py` e `python manage.py load_observations` novamente (nada é duplicado).
> Para um CSV reproduzível: `python scripts/seed.py --end 2026-12-07T10:00:00Z`.

### Quais terminais devem ficar abertos

Para usar o sistema, **dois terminais ficam abertos e rodando ao mesmo tempo**. Não feche nem digite outros comandos neles:

| Terminal | Pasta | Comando | Deve mostrar |
|---|---|---|---|
| Backend | raiz do projeto (onde está o `manage.py`) | `.\.venv\Scripts\Activate.ps1` e `python manage.py runserver` | `Starting development server at http://127.0.0.1:8000/` |
| Front-end | `front/` | `npm run dev` | `VITE ... ready` e `Local: http://localhost:5173/` |

Se precisar rodar outros comandos (por exemplo `python scripts/seed.py` ou `python manage.py load_observations`), abra um **terceiro terminal** na raiz do projeto.

Para retomar depois de fechar tudo:

```powershell
# Terminal 1 (backend)
cd C:\caminho\para\cogmo_hidrologico
.\.venv\Scripts\Activate.ps1
python manage.py runserver

# Terminal 2 (front-end)
cd C:\caminho\para\cogmo_hidrologico\front
npm run dev
```

## Solução de problemas

| Sintoma | Causa provável e solução |
|---|---|
| `can't open file '...\manage.py'` | Você está na pasta errada. Os comandos Python rodam na **raiz** (onde está o `manage.py`); `npm` roda dentro de `front/`. |
| Navegador mostra `ERR_CONNECTION_REFUSED` em `localhost:5173` | O servidor do front não está rodando (terminal fechado ou interrompido). Entre em `front/` e rode `npm run dev`; recarregue a página quando aparecer `Local: http://localhost:5173/`. Se o erro for em `localhost:8000`, o backend é que está parado: rode `python manage.py runserver` na raiz. |
| Front mostra "A API respondeu com erro 500" | Banco sem tabelas/dados. Na raiz: `python manage.py migrate`, `python scripts/seed.py`, `python manage.py load_observations`, reinicie o `runserver`. Veja o erro completo em `http://localhost:8000/api/stations`. |
| Front mostra "Não foi possível conectar à API" | O `runserver` não está ativo em `localhost:8000`. |
| Gráficos vazios | Dados com mais de 72 h: rode o seed e a carga novamente. |
| Redoc/Swagger em branco | Rode `pip install -r requirements.txt` (inclui `drf-spectacular-sidecar`, que serve os arquivos localmente) e reinicie o servidor. |
| `Activate.ps1` bloqueado | `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` e ative o ambiente novamente. |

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
<<<<<<< HEAD
=======
  

## 👥 Autoria

- Autor: Hallison
- Projeto: Desafio COGMO
- Área: Desenvolvimento de Software BackEnd - Python com Django
- Instituição: Instituto Federal de Brasília (IFB)
  
>>>>>>> e8a5ff3160c371dba1cae3173ed8abbf8c68ef06
