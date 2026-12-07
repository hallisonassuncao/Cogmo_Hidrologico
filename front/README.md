# Front-end — Monitor hidrológico (React + Vite)

Painel responsivo que consome a API Django deste projeto. **Dados simulados:** o aviso fica fixo no topo da tela.

## O que tem

- Seleção de estação (rio e município visíveis) e **régua limnimétrica** animada com o nível atual.
- Cartões de resumo com valor, unidade (`m`, `mm/h`) e horário da última leitura em UTC.
- Histórico com abas **Nível / Chuva** (gráficos independentes) e janelas de **12, 24 ou 48 h**.
- Gráfico em SVG próprio, sem biblioteca: linha com área para nível, barras para chuva, tooltip em UTC e no fuso local.
  Lacunas nos dados interrompem a linha (nada é inventado).
- Estados de carregamento, erro com **Tentar novamente** e série vazia.
- Teclado: abas com setas, gráfico focável (← → percorrem as leituras), tabela de dados em "Ver as leituras em tabela".
- Layout para celular e desktop, foco visível e `prefers-reduced-motion` respeitado.

## Como executar

Requisitos: Node 18+.

```bash
cd front
npm install
npm run dev          # http://localhost:5173
```

Com o backend rodando em `http://localhost:8000` (`python manage.py runserver`), o Vite encaminha `/api` para ele, sem
problemas de CORS. Para outro endereço: `VITE_PROXY_TARGET=http://host:porta npm run dev`.

### Modo mock (sem backend)

```bash
VITE_API_MODE=mock npm run dev        # Linux/macOS
$env:VITE_API_MODE="mock"; npm run dev   # PowerShell
```

No mock, demonstre os estados pela URL: `?cenario=espera`, `?cenario=erro` ou `?cenario=vazio`.

Build de produção: `npm run build` (saída em `dist/`).

## Estrutura

```
src/
├── api.js        # cliente: API real e mock
├── App.jsx       # página, estados e controles
├── Chart.jsx     # gráfico SVG (linha/barras, tooltip, teclado)
├── Gauge.jsx     # régua limnimétrica
├── format.js     # números pt-BR e horários UTC
└── styles.css
```
