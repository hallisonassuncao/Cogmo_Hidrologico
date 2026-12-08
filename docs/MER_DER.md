# Modelo de dados — MER e DER

## MER (modelo entidade-relacionamento, conceitual)

**Entidades**

| Entidade | Atributos | Identificador |
|---|---|---|
| **Estação** | nome, rio, município | código (ex.: `EST-01`) |
| **Observação** | métrica (`level`/`rain`), instante da leitura (UTC), valor, unidade, origem | estação + métrica + instante |

**Relacionamento:** uma **Estação** *registra* zero ou muitas **Observações** (1 : N). Cada
Observação pertence a exatamente uma Estação. A Observação é uma entidade fraca em relação
à Estação (depende dela para existir).

```mermaid
flowchart LR
    E[Estação] -- "1 registra N" --> O[Observação]
    E --- a1((nome)):::attr
    E --- a2((rio)):::attr
    E --- a3((município)):::attr
    O --- b1((métrica)):::attr
    O --- b2((observed_at UTC)):::attr
    O --- b3((valor)):::attr
    O --- b4((unidade)):::attr
    O --- b5((origem)):::attr
    classDef attr fill:#fff,stroke:#888;
```

## DER (diagrama entidade-relacionamento, lógico/físico)

```mermaid
erDiagram
    STATION ||--o{ OBSERVATION : "registra"
    STATION {
        varchar id PK "ex.: EST-01"
        varchar name
        varchar river
        varchar municipality
    }
    OBSERVATION {
        bigint id PK
        varchar station_id FK
        varchar metric "level | rain"
        datetime observed_at "UTC"
        float value
        varchar unit "m | mm/h"
        varchar source "synthetic"
    }
```

## Regras de integridade

- `OBSERVATION.station_id` → `STATION.id` (chave estrangeira, `ON DELETE CASCADE`).
- `UNIQUE (station_id, metric, observed_at)`: impede duplicidade e torna a carga do seed repetível.
- `CHECK (metric IN ('level','rain'))`.
- Índice `(station_id, metric, observed_at)` para acelerar as consultas de série.
- Unidades fixas por métrica: nível em metros (`m`), chuva em milímetros por hora (`mm/h`).
- Horários armazenados e servidos em UTC (ISO 8601). Lacunas não são preenchidas.
