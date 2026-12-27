<div align="center">

<!-- Animated Header Banner -->
<img src="https://capsule-render.vercel.app/api?type=waving&color=0:0f172a,50:1d4ed8,100:0ea5e9&height=205&section=header&text=Painel%20Operacional%20%26%20BI&fontSize=42&fontColor=ffffff&animation=twinkling&desc=Faturamento%2C%20Produ%C3%A7%C3%A3o%2C%20Expedi%C3%A7%C3%A3o%2C%20Frete%2C%20SLA%20%26%20Forecast%20em%20Python%20%2B%20Streamlit&descAlign=50&descAlignY=74" width="100%" />

<!-- Animated Typing SVG -->
<a href="https://github.com/Retr00-Br">
  <img src="https://readme-typing-svg.demolab.com?font=JetBrains+Mono&weight=600&size=19&duration=2600&pause=900&color=38BDF8&center=true&vCenter=true&repeat=true&width=960&lines=Streamlit+%2B+Plotly+Interactive+BI+%26+Operations+Suite;Multi-Filial+Analytics+%2B+Choropleth+UF+Maps+%2B+SLA+Farol;5+Statistical+%26+DS+Forecast+Models+(OLS%2C+Ridge%2C+Poly%2C+Holt%2C+Ensemble);Backtest+Audit+%3A+Previs%C3%A3o+X+Real+%26+Anti-Overlap+Charts" alt="Typing SVG" />
</a>

<br />

<!-- Tech & Domain Badges -->
![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-Interactive_BI-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-Dynamic_Charts-3F4F75?style=for-the-badge&logo=plotly&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-ETL_%26_Aggregations-150458?style=for-the-badge&logo=pandas&logoColor=white)
![NumPy](https://img.shields.io/badge/NumPy-Linear_Algebra_%26_DS-013243?style=for-the-badge&logo=numpy&logoColor=white)
![Status](https://img.shields.io/badge/Status-Production_Ready-16A34A?style=for-the-badge)

</div>

---

## 📑 Sumário

- [Visão Geral](#-visão-geral)
- [Arquitetura & Fluxo de Dados](#-arquitetura--fluxo-de-dados)
- [Módulos & Funcionalidades](#-módulos--funcionalidades)
- [Guia Técnico Detalhado de Código (Base de Pesquisa Futura)](#-guia-técnico-detalhado-de-código-base-de-pesquisa-futura)
  - [1. `ui_config.py` — Identidade Visual & Cabeçalho](#1-ui_configpy--identidade-visual--cabeçalho)
  - [2. `kpis.py` — KPIs, Recordes e Benchmarks](#2-kpispy--kpis-recordes-e-benchmarks)
  - [3. `charts_faturamento.py` — Faturamento Diário, Mensal e Matriz vs. Filiais](#3-charts_faturamentopy--faturamento-diário-mensal-e-matriz-vs-filiais)
  - [4. `charts_producao.py` — Produção, Backlog e Expedição](#4-charts_producaopy--produção-backlog-e-expedição)
  - [5. `charts_frete.py` — Frete Terceirizado & Transportadoras](#5-charts_fretepy--frete-terceirizado--transportadoras)
  - [6. `expedicao_geral.py` — Expedição por Filial, Romaneio e Cliente](#6-expedicao_geralpy--expedição-por-filial-romaneio-e-cliente)
  - [7. `sla_farol.py` — Farol SLA & Pendências de Retorno](#7-sla_farolpy--farol-sla--pendências-de-retorno)
  - [8. `tables.py` — Rankings Top/Bottom 10, Anti-PF, Mapa UF e Base Consolidada](#8-tablespy--rankings-topbottom-10-anti-pf-mapa-uf-e-base-consolidada)
  - [9. `forecast_ds.py` — Motor Estatístico DS & Auditoria Previsão X Real](#9-forecast_dspy--motor-estatístico-ds--auditoria-previsão-x-real)
- [Padrões, Fórmulas & Truques Reutilizáveis](#-padrões-fórmulas--truques-reutilizáveis)
- [Estrutura do Repositório](#-estrutura-do-repositório)
- [Instalação & Execução](#-instalação--execução)
- [Autor](#-autor)

---

## 🎯 Visão Geral

O **Painel Operacional & BI** é uma suíte modular em **Python + Streamlit + Plotly** voltada para monitoramento financeiro, produtivo, logístico e estatístico. Além da operação diária, este `README.md` foi expandido para funcionar como **caderno técnico de referência**, detalhando regras de negócio, tratamento de bordas, álgebra linear aplicada a séries temporais e estratégias de legibilidade em gráficos densos.

---

## 🧭 Arquitetura & Fluxo de Dados

```mermaid
flowchart LR
    subgraph Sources["Fontes de Dados"]
        A1["ExpedicaoGeral.xlsx"]
        A2["SLA.xls"]
        A3["Bases Diárias / Frete / MNOP / Clientes"]
    end

    subgraph Loader["Ingestão & Normalização"]
        B1["utils/loader.py\n(DataFrames Diários, Frete, MNOP, SLA)"]
    end

    subgraph UI["Camada de Apresentação"]
        C1["ui_config.py\nDashboardUI"]
        C2["kpis.py\nKPIs & Recordes"]
    end

    subgraph Analytics["Módulos Analíticos"]
        D1["charts_faturamento.py"]
        D2["charts_producao.py"]
        D3["charts_frete.py"]
        D4["expedicao_geral.py"]
        D5["sla_farol.py"]
        D6["tables.py\n(Top/Bottom 10 + GeoJSON UF)"]
    end

    subgraph DS["Data Science & Auditoria"]
        E1["forecast_ds.py\nOLS · Ridge · Poly2 · Holt · Ensemble"]
        E2["Comparação Previsão X Real\n(Backtest & Placar Diário)"]
    end

    Sources --> Loader --> UI
    Loader --> Analytics
    Loader --> DS
