<div align="center">

<!-- Header Banner -->
<img src="https://capsule-render.vercel.app/api?type=waving&color=0:0f172a,50:1d4ed8,100:0ea5e9&height=190&section=header&text=Painel%20Operacional%20%26%20BI&fontSize=38&fontColor=ffffff&animation=twinkling&desc=Faturamento%2C%20Produ%C3%A7%C3%A3o%2C%20Expedi%C3%A7%C3%A3o%2C%20Frete%2C%20SLA%20%26%20Forecast&descAlign=50&descAlignY=72" width="100%" />

<!-- Typing SVG (curto e centralizado para não cortar) -->
<a href="https://github.com/Retr00-Br">
  <img src="https://readme-typing-svg.demolab.com?font=JetBrains+Mono&weight=600&size=18&duration=2400&pause=900&color=38BDF8&center=true&vCenter=true&repeat=true&width=760&height=44&lines=Streamlit+%2B+Plotly+BI+Suite;Multi-Filial+%2B+Mapa+UF+%2B+SLA;OLS+%7C+Ridge+%7C+Poly2+%7C+Holt+%7C+Ensemble;Backtest+%3A+Previs%C3%A3o+X+Real" alt="Typing SVG" />
</a>

<br />

<!-- Badges estáveis -->
![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge)
![Streamlit](https://img.shields.io/badge/Streamlit-BI-FF4B4B?style=for-the-badge)
![Plotly](https://img.shields.io/badge/Plotly-Charts-3F4F75?style=for-the-badge)
![Pandas](https://img.shields.io/badge/Pandas-ETL-150458?style=for-the-badge)
![NumPy](https://img.shields.io/badge/NumPy-DS-013243?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Ready-16A34A?style=for-the-badge)

</div>

---

## 📑 Sumário

- [Visão Geral](#visão-geral)
- [Arquitetura & Fluxo de Dados](#arquitetura--fluxo-de-dados)
- [Módulos & Funcionalidades](#módulos--funcionalidades)
- [Guia Técnico Detalhado de Código](#guia-técnico-detalhado-de-código)
  - [1. ui_config.py](#1-ui_configpy--identidade-visual--cabeçalho)
  - [2. kpis.py](#2-kpispy--kpis-recordes-e-benchmarks)
  - [3. charts_faturamento.py](#3-charts_faturamentopy--faturamento-diário-mensal-e-matriz-vs-filiais)
  - [4. charts_producao.py](#4-charts_producaopy--produção-backlog-e-expedição)
  - [5. charts_frete.py](#5-charts_fretepy--frete-terceirizado--transportadoras)
  - [6. expedicao_geral.py](#6-expedicao_geralpy--expedição-por-filial-romaneio-e-cliente)
  - [7. sla_farol.py](#7-sla_farolpy--farol-sla--pendências-de-retorno)
  - [8. tables.py](#8-tablespy--rankings-topbottom-10-anti-pf-mapa-uf-e-base-consolidada)
  - [9. forecast_ds.py](#9-forecast_dspy--motor-estatístico-ds--auditoria-previsão-x-real)
- [Padrões, Fórmulas & Truques Reutilizáveis](#padrões-fórmulas--truques-reutilizáveis)
- [Estrutura do Repositório](#estrutura-do-repositório)
- [Instalação & Execução](#instalação--execução)
- [Autor](#autor)

---

## Visão Geral

O **Painel Operacional & BI** é uma suíte modular em **Python + Streamlit + Plotly** voltada para monitoramento financeiro, produtivo, logístico e estatístico. Este `README.md` reúne tanto a apresentação do projeto quanto um caderno técnico de consulta para futuras implementações.

---

## Arquitetura & Fluxo de Dados

```mermaid
flowchart TB
    subgraph Fontes
        A1[ExpedicaoGeral.xlsx]
        A2[SLA.xls]
        A3[Bases Diárias / Frete / MNOP]
    end

    B[utils/loader.py]

    subgraph UI
        C1[ui_config.py]
        C2[kpis.py]
    end

    subgraph Analises
        D1[charts_faturamento.py]
        D2[charts_producao.py]
        D3[charts_frete.py]
        D4[expedicao_geral.py]
        D5[sla_farol.py]
        D6[tables.py]
    end

    subgraph Forecast
        E1[forecast_ds.py]
        E2[Previsão X Real]
    end

    A1 --> B
    A2 --> B
    A3 --> B
    B --> UI
    B --> Analises
    B --> Forecast
    E1 --> E2
