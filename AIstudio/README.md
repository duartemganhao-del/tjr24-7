# Sistema Algorítmico TJR - Assistente de Day Trading S&P 500 (V1.6)

Aplicação profissional em Python para apoio à decisão e análise em tempo real do mercado **S&P 500 (ES)**, implementando a metodologia **TJR (Time & Price + Liquidez Dinâmica + Smart Money Concepts)**.

---

## 🎯 Objetivo e Filosofia

O sistema analisa continuamente a estrutura do S&P 500 e aconselha ordens de forma estritamente determinística. **A aplicação nunca executa ordens automaticamente**; apenas emite alertas visuais e sonoros de alta visibilidade quando **TODAS** as condições da estratégia TJR são satisfeitas.

* **Foco Exclusivo**: S&P 500 (E-mini Futures / Index).
* **Limite Severo de Sinais**: Máximo de 2 sinais por sessão diária para garantir elevada seletividade e qualidade.
* **Aconselhamento Claro**:
  * 🟢 **COMPRAR AGORA** (LONG)
  * 🔴 **VENDER AGORA** (SHORT)
* **Parâmetros Calculados**: Entrada, Stop Loss (exatamente 2 ticks além do extremo do sweep), Take Profit 1 (1:2 R:R), Take Profit 2 (1:3.5 R:R), Rácio Risco/Retorno e Grau de Confiança (%).

---

## 🏗️ Arquitetura de Software Modular

```
project/
├── app.py                     # Ponto de entrada Streamlit & Auto-refresh
├── config.py                  # Parâmetros globais, horários EST, gestão de risco
├── requirements.txt           # Dependências Python
├── .env.example               # Exemplo de variáveis de ambiente
├── README.md                  # Documentação do projeto
├── core/
│   ├── state_machine.py       # Máquina de Estados Finitos (FSM)
│   └── engine.py              # Orquestrador TJREngineOrchestrator
├── engines/
│   ├── data_engine.py         # Gestão e cache de dados OHLCV
│   ├── session_engine.py      # Gestão do tempo e janelas operacionais EST (DST-aware)
│   ├── bias_engine.py         # Cálculo do Daily Bias (1D)
│   ├── liquidity_engine.py    # Deteção de Níveis HTF e Varreduras (Sweeps >= 35%)
│   ├── structure_engine.py    # Pontos de Swing Fractais (5-velas), MSS e BOS
│   ├── fvg_engine.py          # Identificação de Fair Value Gaps (FVG) e iFVG
│   ├── orderblock_engine.py   # Deteção de Order Blocks (OB)
│   ├── risk_engine.py         # Dimensionamento de Lotes, SL de 2 Ticks, TP1/TP2
│   ├── signal_engine.py       # Fluxo sequencial obrigatório de confirmação
│   └── alert_engine.py        # Compilador do alerta central e checklist
├── providers/
│   ├── base_provider.py       # Interface abstrata DataProvider
│   └── yfinance_provider.py   # Implementação yfinance (substituível por Twelve Data)
├── ui/
│   ├── theme.py               # Tema escuro personalizado estilo TradingView
│   ├── topbar.py              # Barra superior de estado (Sessão Americana ATIVA/INATIVA)
│   ├── sidebar.py             # Painel lateral com métricas chave (20% largura)
│   ├── charts.py              # Gráfico Candlestick Plotly com sobreposições (80% largura)
│   ├── alert_modal.py         # Alerta central gigante (Popup / Banner)
│   └── history.py             # Tabela de histórico de sinais e auditoria
└── utils/
    ├── time_utils.py          # Conversão de fuso horário America/New_York
    ├── logger.py              # Sistema de logs estruturados
    └── db.py                  # Persistência local SQLite (audit trail)
```

---

## 🔁 Fluxo de Confirmação Obrigatório do Motor de Sinais

1. **Daily Bias** (Determinado no gráfico diário).
2. **Níveis de Liquidez HTF** (PDH, PDL, Asian High/Low, London High/Low, Session High/Low).
3. **Liquidity Sweep** (Varredura de nível HTF com filtro estrito de pavio $\ge 35\%$).
4. **Market Structure Shift (MSS)** (Fecho de corpo na vela M5 quebra o Swing Point mais recente).
5. **Fair Value Gap (FVG)** (Desequilíbrio de 3 velas em M1 ou M5).
6. **Reteste e Equilíbrio** (Entrada no FVG dentro da zona de Discount para Compra ou Premium para Venda).
7. **Cálculo de Risco**:
   * **Stop Loss**: Posicionado exatamente a 2 ticks (0.50 pontos no ES) além do extremo da vela que realizou o Sweep.
   * **Take Profit 1**: Rácio de 1:2.0 (Fecho parcial de 50% e mudança do SL para Breakeven).
   * **Take Profit 2**: Rácio de 1:3.5 (Fecho final da posição ou alvo na liquidez oposta).
8. **Emissão de Alerta**: Apresentado no centro do ecrã com checklist de validação e grau de confiança (%).

---

## ⏰ Horários da Sessão Americana (America/New_York EST)

* **00:00 EST**: Reset diário de variáveis.
* **07:30 EST**: Fase de Preparação (Cálculo de níveis PDH, PDL, Asian & London).
* **08:30 - 11:30 EST**: **Janela Principal de Execução (NY Kill Zone)**.
* **15:45 EST**: Hard Close (Encerramento de monitorização da sessão).

---

## 🚀 Como Executar Localmente

### 1. Instalar dependências
```bash
pip install -r requirements.txt
```

### 2. Executar a aplicação Streamlit
```bash
streamlit run app.py --server.port 3000 --server.address 0.0.0.0
```

Navegue para `http://localhost:3000` para aceder à interface estilo TradingView.
