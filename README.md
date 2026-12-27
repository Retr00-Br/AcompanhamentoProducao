<div align="center">

# 📊 Painel Operacional & BI

**Faturamento • Produção • Expedição • Frete Terceirizado • SLA Farol • Previsão (Data Science)**

`Python 3.10+` &nbsp;•&nbsp; `Streamlit` &nbsp;•&nbsp; `Plotly` &nbsp;•&nbsp; `Pandas` &nbsp;•&nbsp; `NumPy` &nbsp;•&nbsp; `Status: Production Ready`

<a href="https://github.com/Retr00-Br">
  <img src="https://readme-typing-svg.demolab.com?font=JetBrains+Mono&weight=600&size=18&duration=2400&pause=900&color=38BDF8&center=true&vCenter=true&repeat=true&width=760&height=42&lines=Streamlit+%2B+Plotly+Interactive+BI+Suite;Multi-Filial+%2B+Mapa+UF+%2B+Farol+SLA;OLS+%7C+Ridge+%7C+Poly2+%7C+Holt+%7C+Ensemble;Backtest+%3A+Previs%C3%A3o+X+Real" alt="Painel Operacional & BI" />
</a>

</div>

---

<a id="sumario"></a>
## 📑 Sumário

- [1. Visão Geral](#visao-geral)
- [2. Arquitetura & Fluxo de Dados](#arquitetura)
- [3. Módulos & Funcionalidades](#modulos)
- [4. Guia Técnico Detalhado de Código (Base de Pesquisa Futura)](#guia-tecnico)
  - [4.1. `ui_config.py` — Identidade Visual & Cabeçalho](#mod-ui-config)
  - [4.2. `kpis.py` — KPIs, Recordes e Benchmarks](#mod-kpis)
  - [4.3. `charts_faturamento.py` — Faturamento Diário, Mensal e Matriz vs. Filiais](#mod-faturamento)
  - [4.4. `charts_producao.py` — Produção, Backlog e Expedição](#mod-producao)
  - [4.5. `charts_frete.py` — Frete Terceirizado & Transportadoras](#mod-frete)
  - [4.6. `expedicao_geral.py` — Expedição por Filial, Romaneio e Cliente](#mod-expedicao)
  - [4.7. `sla_farol.py` — Farol SLA & Pendências de Retorno](#mod-sla)
  - [4.8. `tables.py` — Rankings Top/Bottom 10, Anti-PF, Mapa UF e Base Consolidada](#mod-tables)
  - [4.9. `forecast_ds.py` — Motor Estatístico DS & Auditoria Previsão X Real](#mod-forecast)
- [5. Padrões, Fórmulas & Truques Reutilizáveis](#padroes)
- [6. Estrutura do Repositório](#estrutura)
- [7. Instalação & Execução](#instalacao)
- [8. Autor](#autor)

---

<a id="visao-geral"></a>
## 🎯 1. Visão Geral

O **Painel Operacional & BI** é uma suíte modular desenvolvida em **Python + Streamlit + Plotly** para consolidar indicadores financeiros, produtivos, logísticos e estatísticos em uma única interface.

Além de atender à operação diária, este `README.md` foi estruturado como **caderno técnico de referência**, documentando decisões de engenharia, regras de negócio, fórmulas matemáticas, heurísticas de limpeza de dados e estratégias de visualização anti-sobreposição para futuras implementações.

[⬆️ Voltar ao Sumário](#sumario)

---

<a id="arquitetura"></a>
## 🧭 2. Arquitetura & Fluxo de Dados

```mermaid
flowchart TB
    subgraph Fontes["1. Fontes de Dados"]
        A1["ExpedicaoGeral.xlsx"]
        A2["SLA.xls"]
        A3["Bases Diárias / Frete / MNOP / Clientes"]
    end

    B["2. utils/loader.py\n(Ingestão & Normalização)"]

    subgraph UI["3. Camada de Apresentação"]
        C1["ui_config.py\nDashboardUI"]
        C2["kpis.py\nKPIs & Recordes"]
    end

    subgraph Analises["4. Módulos Analíticos"]
        D1["charts_faturamento.py"]
        D2["charts_producao.py"]
        D3["charts_frete.py"]
        D4["expedicao_geral.py"]
        D5["sla_farol.py"]
        D6["tables.py\n(Top/Bottom 10 + Mapa UF)"]
    end

    subgraph Forecast["5. Data Science & Auditoria"]
        E1["forecast_ds.py\nOLS · Ridge · Poly2 · Holt · Ensemble"]
        E2["Previsão X Real\n(Backtest & Placar Diário)"]
    end

    A1 --> B
    A2 --> B
    A3 --> B
    B --> UI
    B --> Analises
    B --> Forecast
    E1 --> E2
