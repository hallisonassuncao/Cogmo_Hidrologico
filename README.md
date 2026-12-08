# 🌊 Sistema de Monitoramento Hidrológico — Desafio COGMO

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-092E20?style=for-the-badge&logo=django&logoColor=white)
![React](https://img.shields.io/badge/React-20232A?style=for-the-badge&logo=react&logoColor=61DAFB)
![SQLite](https://img.shields.io/badge/SQLite-07405E?style=for-the-badge&logo=sqlite&logoColor=white)
![Vite](https://img.shields.io/badge/Vite-646CFF?style=for-the-badge&logo=vite&logoColor=white)

## 📋 Sobre o projeto

Sistema de monitoramento hidrológico desenvolvido para o Desafio COGMO, utilizando uma arquitetura Full Stack com Python, Django REST Framework e React.

A aplicação disponibiliza uma API REST para consulta de estações fictícias e observações sintéticas de nível dos rios (m) e intensidade de chuva (mm/h).

O projeto é uma adaptação do desafio originalmente proposto em Node.js, Express e SQLite.

> [!WARNING]
> Os dados apresentados são exclusivamente simulados para fins educacionais. Não representam rios reais e não devem ser utilizados para alertas ou tomadas de decisões.
>
> Todas as respostas da API incluem `"simulated": true` e um `disclaimer`.

---

## 🎯 Objetivos

- Monitorar estações hidrológicas simuladas.
- Consultar níveis dos rios e intensidade das chuvas.
- Disponibilizar séries históricas de observações.
- Integrar uma API REST com uma interface web.
- Aplicar boas práticas de desenvolvimento de software.
- Garantir a integridade e a consistência dos dados.

---

## 🚀 Funcionalidades

- Cadastro simulado de estações hidrológicas.
- Listagem de estações de monitoramento.
- Consulta das últimas observações registradas.
- Histórico de nível dos rios e intensidade das chuvas.
- Janelas de consulta entre 1 e 72 horas.
- Dashboard interativo desenvolvido em React.
- Geração automática de dados sintéticos em CSV.
- Importação de dados sem duplicação de registros.
- Validação de parâmetros da API.
- Tratamento padronizado de erros HTTP.
- Documentação interativa com Swagger UI e Redoc.
- Testes automatizados.

---

## 🛠️ Tecnologias utilizadas

| Tecnologia | Finalidade |
|---|---|
| Python | Linguagem principal do backend |
| Django | Framework de desenvolvimento web |
| Django REST Framework | Desenvolvimento da API REST |
| React | Desenvolvimento da interface |
| Vite | Ambiente de desenvolvimento frontend |
| JavaScript | Interatividade da aplicação |
| HTML5 | Estrutura da interface |
| CSS3 | Estilização da aplicação |
| SQLite | Banco de dados relacional |
| Swagger UI | Documentação interativa |
| Redoc | Documentação da API |
| Git e GitHub | Controle de versão |

---

## 📂 Estrutura do projeto

```text
cogmo_hidrologico/
│
├── config/
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
│
├── monitoring/
│   ├── migrations/
│   ├── management/
│   │   └── commands/
│   │       └── load_observations.py
│   ├── models.py
│   ├── services.py
│   ├── serializers.py
│   ├── views.py
│   ├── urls.py
│   ├── exceptions.py
│   └── tests.py
│
├── scripts/
│   └── seed.py
│
├── data/
│   ├── stations.csv
│   └── observations.csv
│
├── front/
│   └── README.md
│
├── docs/
│   └── MER_DER.md
│
├── .env.example
├── .gitignore
├── requirements.txt
├── manage.py
└── README.md
```

---

## ⚙️ Pré-requisitos

Antes de executar o projeto, instale:

- Python 3.10 ou superior.
- Node.js em versão compatível com o Vite instalado.
- npm.
- Git.
- Visual Studio Code (recomendado).

---

## 💻 Instalação e execução

### 1. Clonar o repositório

```bash
git clone https://github.com/hallisonassuncao/cogmo_hidrologico.git
```

```bash
cd cogmo_hidrologico
```

### 2. Configurar o backend — Windows

Crie o ambiente virtual:

```powershell
python -m venv .venv
```

Ative o ambiente virtual:

```powershell
.\.venv\Scripts\Activate.ps1
```

Instale as dependências:

```powershell
pip install -r requirements.txt
```

Gere os dados simulados:

```powershell
python scripts/seed.py
```

Execute as migrações:

```powershell
python manage.py migrate
```

Carregue as observações no banco de dados:

```powershell
python manage.py load_observations
```

Inicie o servidor:

```powershell
python manage.py runserver
```

Backend disponível em:

http://localhost:8000

### 3. Configurar o backend — Linux/macOS

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python scripts/seed.py
python manage.py migrate
python manage.py load_observations
python manage.py runserver
```

### 4. Configurar o frontend

Abra um segundo terminal:

```powershell
cd front
npm install
npm run dev
```

Frontend disponível em:

http://localhost:5173

> O backend e o frontend devem permanecer em execução simultaneamente, em terminais separados.

---

## 🖥️ Ambiente de execução

| Serviço | Endereço |
|---|---|
| Frontend | http://localhost:5173 |
| Backend | http://localhost:8000 |
| API REST | http://localhost:8000/api/ |
| Swagger UI | http://localhost:8000/api/docs/ |
| Redoc | http://localhost:8000/api/redoc/ |
| OpenAPI Schema | http://localhost:8000/api/schema/ |

---

## 📡 Endpoints da API

| Método | Endpoint | Descrição |
|---|---|---|
| GET | `/api/stations` | Lista todas as estações |
| GET | `/api/stations/{id}/summary` | Resumo da estação |
| GET | `/api/stations/{id}/series?metric=level&hours=24` | Histórico de nível do rio |
| GET | `/api/stations/{id}/series?metric=rain&hours=24` | Histórico de chuva |

### Parâmetros de consulta

| Parâmetro | Descrição |
|---|---|
| `id` | Identificador da estação |
| `metric` | Métrica: `level` ou `rain` |
| `hours` | Janela entre 1 e 72 horas, padrão 24 |

### Exemplo de requisição

```http
GET /api/stations/EST-02/summary
```

### Exemplo de resposta

```json
{
  "simulated": true,
  "disclaimer": "Dados simulados para fins didáticos.",
  "station": {
    "id": "EST-02",
    "name": "Estação Vale Verde",
    "river": "Rio Verde",
    "municipality": "Vale Verde"
  },
  "latest": {
    "level": {
      "value": 1.31,
      "unit": "m",
      "observed_at": "2026-12-07T11:00:00Z"
    },
    "rain": {
      "value": 0.0,
      "unit": "mm/h",
      "observed_at": "2026-12-07T11:00:00Z"
    }
  }
}
```

### Consulta de série histórica

```http
GET /api/stations/EST-01/series?metric=rain&hours=6
```

### Códigos HTTP

| Código | Descrição |
|---|---|
| 200 | Requisição realizada com sucesso |
| 400 | Parâmetros inválidos |
| 404 | Estação não encontrada |
| 500 | Erro interno do servidor |

Quando não existem observações na janela solicitada, a API retorna HTTP 200 com `points: []`, sem inventar registros para preencher lacunas.

---

## 🌎 Estações de monitoramento

O sistema utiliza estações fictícias para simular diferentes condições hidrológicas.

A lista de estações é definida no arquivo:

```text
scripts/seed.py
```

As estações possuem os seguintes atributos:

- Identificador único.
- Nome da estação.
- Nome do rio.
- Município.
- Observações de nível e chuva associadas.

Para atualizar as estações e gerar novas observações:

```powershell
python scripts/seed.py
python manage.py load_observations
```

A importação pode ser executada diversas vezes sem duplicar registros existentes.

---

## 🗄️ Banco de dados

O projeto utiliza SQLite integrado ao ORM do Django.

### Diagrama Entidade-Relacionamento (DER)

```mermaid
erDiagram
    STATION ||--o{ OBSERVATION : registra

    STATION {
        varchar id PK
        varchar name
        varchar river
        varchar municipality
    }

    OBSERVATION {
        bigint id PK
        varchar station_id FK
        varchar metric
        datetime observed_at
        float value
        varchar unit
        varchar source
    }
```

### Regras de integridade

- Cada estação possui um identificador único.
- Uma estação pode possuir várias observações.
- Cada observação pertence a uma estação.
- As observações utilizam horários em UTC.
- Os registros não são duplicados.
- As unidades de medida são definidas pela métrica.
- Nível dos rios: metros (m).
- Intensidade da chuva: milímetros por hora (mm/h).

Mais detalhes em [MER e DER](docs/MER_DER.md).

---

## 🏗️ Arquitetura do sistema

```mermaid
flowchart LR
    A[Usuário] --> B[Frontend React]
    B --> C[API REST Django]
    C --> D[Services]
    D --> E[ORM Django]
    E --> F[(SQLite)]
    G[Seed Python] --> H[Arquivos CSV]
    H --> I[Load Observations]
    I --> F
```

A aplicação utiliza separação de responsabilidades entre interface, API, regras de negócio e persistência de dados.

---

## 🧪 Testes automatizados

Para executar os testes:

```powershell
python manage.py test
```

Os testes auxiliam na validação das funcionalidades, das regras de negócio e do comportamento da API.

---

## 🔐 Configurações de ambiente

As configurações opcionais estão disponíveis no arquivo `.env.example`.

| Variável | Finalidade |
|---|---|
| `DJANGO_SECRET_KEY` | Chave secreta do Django |
| `DJANGO_DEBUG` | Modo de depuração |
| `DJANGO_ALLOWED_HOSTS` | Hosts permitidos |
| `CORS_ALLOWED_ORIGINS` | Origens autorizadas |

O arquivo `.env` não deve ser enviado ao GitHub.

---

## 🎮 Modo de demonstração

O frontend possui um modo mock que permite executar a interface sem o backend.

### Windows

```powershell
cd front
$env:VITE_API_MODE="mock"
npm run dev
```

### Linux/macOS

```bash
cd front
VITE_API_MODE=mock npm run dev
```

Cenários disponíveis:

- `?cenario=espera`
- `?cenario=erro`
- `?cenario=vazio`

Para utilizar a API real, configure `VITE_API_MODE=real`.

---

## 🔄 Atualização dos dados

As consultas históricas são relativas ao instante atual.

Caso os dados tenham sido gerados há mais de 72 horas, os gráficos poderão ficar vazios.

Para atualizar:

```powershell
python scripts/seed.py
python manage.py load_observations
```

Para gerar dados com uma data específica:

```powershell
python scripts/seed.py --end 2026-12-07T10:00:00Z
```

---

## 🔧 Solução de problemas

| Problema | Solução |
|---|---|
| `manage.py` não encontrado | Execute os comandos na raiz do projeto |
| Frontend não abre | Execute `npm run dev` na pasta `front` |
| Backend não abre | Execute `python manage.py runserver` |
| API retorna erro 500 | Execute as migrações e carregue os dados |
| Gráficos vazios | Gere e importe novas observações |
| Swagger ou Redoc em branco | Reinstale as dependências do backend |
| Ambiente virtual bloqueado | Ajuste a política de execução do PowerShell |

Caso o PowerShell bloqueie a ativação do ambiente virtual:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

---

## 📐 Decisões de projeto

- Utilização do SQLite para facilitar a execução local.
- ORM do Django para consultas parametrizadas.
- Separação de responsabilidades entre models, services, serializers e views.
- Controle de duplicidade com restrição de unicidade.
- Importação eficiente utilizando `bulk_create(ignore_conflicts=True)`.
- Padronização de horários em UTC e ISO 8601.
- Integração entre frontend e backend por meio de API REST.
- Configuração de CORS para comunicação local.
- Documentação automatizada com OpenAPI.

---

## 📈 Melhorias futuras

- Integração com sensores hidrológicos reais.
- Autenticação e autorização de usuários.
- Sistema de alertas hidrológicos.
- Mapas interativos e geolocalização.
- Integração com PostgreSQL.
- Containerização com Docker.
- Implantação em ambiente de produção.
- Modelos de inteligência artificial para análise preditiva.

Essas funcionalidades representam possibilidades de evolução e não fazem parte do escopo atual.

---

## 👨‍💻 Autoria

- **Autor:** Hallison Assunção
- **Projeto:** Desafio COGMO
- **Área:** Desenvolvimento de Software Full Stack
- **Instituição:** Instituto Federal de Brasília (IFB)
- **Backend:** Python e Django REST Framework
- **Frontend:** React e Vite
- **Banco de dados:** SQLite

[![GitHub](https://img.shields.io/badge/GitHub-181717?style=for-the-badge&logo=github&logoColor=white)](https://github.com/hallisonassuncao)

---

<p align="center">
  <strong>Instituto Federal de Brasília — IFB</strong>
</p>

<p align="center">
  Desenvolvido para fins acadêmicos e educacionais.
</p>

<p align="center">
  🌊 Tecnologia, inovação e monitoramento hidrológico.
</p>
