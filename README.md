<div align="center">

# Painel Operacional e BI

**Faturamento • Produção • Expedição • Frete Terceirizado • Farol SLA • Previsão (Data Science)**

`Python 3.10+` &nbsp;•&nbsp; `Streamlit` &nbsp;•&nbsp; `Plotly` &nbsp;•&nbsp; `Pandas` &nbsp;•&nbsp; `NumPy`

<a href="[https://github.com/Retr00-Br](https://github.com/Retr00-Br)">
  <img src="[https://readme-typing-svg.demolab.com?font=JetBrains+Mono&weight=600&size=18&duration=2400&pause=900&color=38BDF8&center=true&vCenter=true&repeat=true&width=760&height=42&lines=Streamlit+%2B+Plotly+Interactive+BI+Suite;Multi-Filial+%2B+Mapa+UF+%2B+Farol+SLA;OLS+%7C+Ridge+%7C+Poly2+%7C+Holt+%7C+Ensemble;Backtest+%3A+Previs%C3%A3o+X+Real](https://readme-typing-svg.demolab.com?font=JetBrains+Mono&weight=600&size=18&duration=2400&pause=900&color=38BDF8&center=true&vCenter=true&repeat=true&width=760&height=42&lines=Streamlit+%2B+Plotly+Interactive+BI+Suite;Multi-Filial+%2B+Mapa+UF+%2B+Farol+SLA;OLS+%7C+Ridge+%7C+Poly2+%7C+Holt+%7C+Ensemble;Backtest+%3A+Previs%C3%A3o+X+Real)" alt="Painel Operacional e BI" />
</a>

</div>

---

## Sumário

- [1. Visão Geral](#1-visão-geral)
- [2. Arquitetura e Fluxo de Dados](#2-arquitetura-e-fluxo-de-dados)
- [3. Módulos e Funcionalidades](#3-módulos-e-funcionalidades)
- [4. Guia Técnico Detalhado de Código](#4-guia-técnico-detalhado-de-código)
  - [4.1 ui_config.py](#41-ui_configpy)
  - [4.2 kpis.py](#42-kpispy)
  - [4.3 charts_faturamento.py](#43-charts_faturamentopy)
  - [4.4 charts_producao.py](#44-charts_producaopy)
  - [4.5 charts_frete.py](#45-charts_fretepy)
  - [4.6 expedicao_geral.py](#46-expedicao_geralpy)
  - [4.7 sla_farol.py](#47-sla_farolpy)
  - [4.8 tables.py](#48-tablespy)
  - [4.9 forecast_ds.py](#49-forecast_dspy)
- [5. Padrões, Fórmulas e Truques Reutilizáveis](#5-padrões-fórmulas-e-truques-reutilizáveis)
- [6. Estrutura do Repositório](#6-estrutura-do-repositório)
- [7. Instalação e Execução](#7-instalação-e-execução)
- [8. Autor](#8-autor)

---

## 1. Visão Geral

O **Painel Operacional e BI** é uma suíte modular desenvolvida em **Python + Streamlit + Plotly** para consolidar indicadores financeiros, produtivos, logísticos e estatísticos em uma única interface.

Além de atender à operação diária, este `README.md` funciona como **caderno técnico de referência**, documentando decisões de engenharia, regras de negócio, fórmulas matemáticas, heurísticas de limpeza de dados e estratégias de visualização anti-sobreposição para consultas futuras.

[Voltar ao Sumário](#sumário)

---

## 2. Arquitetura e Fluxo de Dados

```mermaid
flowchart TB
    subgraph Fontes["1. Fontes de Dados"]
        A1["ExpedicaoGeral.xlsx"]
        A2["SLA.xls"]
        A3["Bases Diarias / Frete / MNOP / Clientes"]
    end

    B["2. utils/loader.py - Ingestao e Normalizacao"]

    subgraph UI["3. Camada de Apresentacao"]
        C1["ui_config.py - DashboardUI"]
        C2["kpis.py - KPIs e Recordes"]
    end

    subgraph Analises["4. Modulos Analiticos"]
        D1["charts_faturamento.py"]
        D2["charts_producao.py"]
        D3["charts_frete.py"]
        D4["expedicao_geral.py"]
        D5["sla_farol.py"]
        D6["tables.py - Top/Bottom 10 e Mapa UF"]
    end

    subgraph Forecast["5. Data Science e Auditoria"]
        E1["forecast_ds.py - OLS, Ridge, Poly2, Holt, Ensemble"]
        E2["Previsao X Real - Backtest e Placar Diario"]
    end

    A1 --> B
    A2 --> B
    A3 --> B
    B --> UI
    B --> Analises
    B --> Forecast
    E1 --> E2
```

[Voltar ao Sumário](#sumário)

---

## 3. Módulos e Funcionalidades

| Módulo | Responsabilidade Principal | Destaques Técnicos |
| :--- | :--- | :--- |
| `ui_config.py` | Cabeçalho HTML/CSS do dashboard | Classe `DashboardUI` com renderização estilizada |
| `kpis.py` | Cards de KPIs financeiros e operacionais | Formatação BRL, recordes diários, filtro por filial e competência |
| `charts_faturamento.py` | Faturamento x Devoluções e comparativo de unidades | Agrupamento diário, mensal e Matriz vs. Filiais (`0101`–`0104`) |
| `charts_producao.py` | Produção, Backlog, Notas Realizadas e Expedição | Cortes por atividade operacional e consolidado mensal |
| `charts_frete.py` | Custos de frete terceirizado e transportadoras | Eixo duplo (`yaxis` / `yaxis2`), donuts, tabela A–U e Top N |
| `expedicao_geral.py` | Análise de romaneios por unidade, data e cliente | Filtros por calendário/mês/semana, Top 10 clientes e tabela auditável |
| `sla_farol.py` | Semáforo SLA de entregas e pendências | Regra baseada em `Dt_Romaneio`, `Dt_Previsao` e `Dt_Entrega_Real` |
| `tables.py` | Rankings Top/Bottom 10, mapa do Brasil e base diária | Filtro anti-PF (`_eh_pessoa_fisica_funcionario`) e Choropleth GeoJSON |
| `forecast_ds.py` | Projeções estatísticas e backtesting | 5 modelos, intervalo de confiança 95%, exportação CSV e Previsão X Real |

[Voltar ao Sumário](#sumário)

---

## 4. Guia Técnico Detalhado de Código

### 4.1 ui_config.py

Encapsula o título, subtítulo e renderização HTML/CSS do topo em `DashboardUI.render_header()`, mantendo a identidade visual isolada do restante dos gráficos.

```python
class DashboardUI:
    def __init__(self):
        self.title = "📊 Painel Operacional & BI"
        self.subtitle = "Acompanhamento de Faturamento, Produção, Expedição e Custos Logísticos"

    def render_header(self):
        st.markdown(
            f"""
            <div style="padding: 10px 0px 15px 0px; border-bottom: 2px solid #e9ecef; margin-bottom: 20px;">
                <h1 style="margin: 0; font-size: 2.0rem; color: #1f2937;">{self.title}</h1>
                <p style="margin: 4px 0 0 0; font-size: 1.0rem; color: #6b7280;">{self.subtitle}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
```

- **Por que usar:** centraliza a estética do cabeçalho em um único módulo reutilizável entre diferentes painéis Streamlit.

[Voltar ao Sumário](#sumário)

---

### 4.2 kpis.py

- **Formatação pt-BR (`_fmt_brl`):** converte números decimais para `R$ 1.234,56` via substituição temporária de separadores, preservando o sinal negativo.
- **Normalização de filiais (`FILIAL_COD_MAP`):** mapeia rótulos de exibição (`0101 - Matriz`, `0102 - Filial RJ`, `0103 - Filial CP`, `0104 - Filial SBC`) para códigos sem zeros à esquerda (`101`–`104`) ao cruzar com a base detalhada de clientes.
- **Cruzamento temporal + filial (`render_kpis_gerais`):** filtra `df_fat_detalhado` pelas competências (`YYYY-MM`) do período selecionado e pela filial ativa antes de calcular o cliente com maior e menor compra.
- **Médias de operação real (`render_kpis_medias`):** usa `dias_exp` (apenas dias com `Total_Expedidos > 0`) para evitar que dias sem saída diluam a média diária de expedição.

```python
FILIAL_COD_MAP = {
    "0101 - Matriz": "101",
    "0102 - Filial RJ": "102",
    "0103 - Filial CP": "103",
    "0104 - Filial SBC": "104",
}

def _fmt_brl(val: float) -> str:
    sinal = "-" if val < 0 else ""
    return f"{sinal}R$ {abs(val):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
```

[Voltar ao Sumário](#sumário)

---

### 4.3 charts_faturamento.py

- **Fallback de colunas:** busca `{unidade}_Fat` e `{unidade}_Dev`; se não existirem no DataFrame filtrado, recai para `Todas as Unidades (Geral)_Fat` e `_Dev`.
- **Supressão de dias inativos:** aplica `mask_ativos = (df_plot[col_fat] > 0) | (df_plot[col_dev].abs() > 0)` antes de renderizar as barras agrupadas (`barmode="group"`).
- **Consolidado mensal íntegro:** prioriza `df_diario_completo` para montar o gráfico mensal, evitando truncar o mês quando o usuário restringe dias no filtro superior.
- **Comparativo Matriz vs. Filiais:** agrega `0101 - Matriz`, `0102 - Filial RJ`, `0103 - Filial CP` e `0104 - Filial SBC` por `Mes_Ano`, usando `cliponaxis=False` para manter rótulos externos visíveis acima das barras.

[Voltar ao Sumário](#sumário)

---

### 4.4 charts_producao.py

- **Janela operacional efetiva:** detecta automaticamente `data_inicio_real` e `data_fim_real` via `mask_dados_prod` (`Notas_Realizadas`, `Saudavel`, `Backlog` ou `Total_Expedidos`), removendo bordas vazias.
- **Separação de escalas e layout:** mantém os gráficos diários em largura total com `tickangle=-45` e organiza os totais mensais lado a lado em `st.columns(2)`.

[Voltar ao Sumário](#sumário)

---

### 4.5 charts_frete.py

- **Alinhamento por outer merge:** cruza faturamento diário e frete agregado por `DATA` com `how="outer"` e `fillna(0.0)`, preservando dias em que houve apenas uma das séries.
- **Eixo duplo (`yaxis` / `yaxis2`):** exibe Faturamento (R$) no eixo primário e `% Frete / Faturamento` no eixo secundário (`overlaying="y"`, `side="right"`), evitando achatamento de escala.
- **Análise por transportadora (`load_resumo_terceiros_MNOP`):** gera dois gráficos de rosca (`hole=0.45`), tabela formatada (Colunas A–U), KPI de maior custo e comparativo `Valor Total NFs` vs. `Custo de Frete` com anotações de `% Frete` e seletor Top 10 / 15 / 20 / Todas.

[Voltar ao Sumário](#sumário)

---

### 4.6 expedicao_geral.py

- **Três modos de filtro temporal:** `Intervalo de Calendário`, `Por Mês` e `Por Semana do Ano` (com início da semana calculado via `d - pd.Timedelta(days=d.weekday())`).
- **Filtros em cascata:** Período -> Matriz/Filial (`0101`–`0106`) -> Cliente (Nome Fantasia), recalculando totais, médias, extremos (maior/menor dia e cliente), Top 10 horizontal e tabela detalhada de romaneios.
- **Ordem cronológica preservada:** fixa `categoryorder="array"` e `categoryarray=ordem_categorias` no eixo X do gráfico dinâmico diário.

[Voltar ao Sumário](#sumário)

---

### 4.7 sla_farol.py

- **Regra oficial:** considera somente notas com `Dt_Romaneio` preenchida; quando há `Dt_Entrega_Real`, avalia cumprimento frente a `Dt_Previsao`; na ausência de baixa, contabiliza em *Pendência de Retorno*.
- **Faixas do farol (`_classificar_farol`):** `No Prazo (≥85%)`, `Atenção (70%–84,9%)`, `Crítico (<70%)` e `Sem Retorno` quando `total_concluidas == 0`.
- **Auditoria:** traz gráfico diário empilhado (`barmode="stack"`), ranking Top 10 transportadoras por SLA, busca por cliente, multiselect por status e `st.expander` para notas pendentes de baixa.

```python
df_filtrado["No_Prazo"] = df_filtrado["Tem_Entrega"] & (
    (~df_filtrado["Tem_Previsao"]) | (df_filtrado["Dt_Entrega_Real"] <= df_filtrado["Dt_Previsao"])
)
df_filtrado["Fora_Prazo"] = df_filtrado["Tem_Entrega"] & df_filtrado["Tem_Previsao"] & (
    df_filtrado["Dt_Entrega_Real"] > df_filtrado["Dt_Previsao"]
)
df_filtrado["Pendencia_Retorno"] = ~df_filtrado["Tem_Entrega"]
```

[Voltar ao Sumário](#sumário)

---

### 4.8 tables.py

- **Filtro anti-pessoa física (`_eh_pessoa_fisica_funcionario`):** combina lista de prenomes (`PRENOMES_BR`), termos corporativos (`TERMOS_PJ_EXCLUSAO`) e exceções homônimas (`EMPRESAS_HOMONIMAS_PF`, como `OSWALDO CRUZ` e `SANTA CASA`) para reduzir distorções no Bottom 10.
- **Chave composta:** cria `Cliente_Loja_UF_Filial` para manter separadas filiais, lojas ou UFs distintas da mesma empresa.
- **Mapa Choropleth com cache:** `_load_brazil_states_geojson()` usa `@st.cache_data(ttl=86400, show_spinner=False)` para carregar o GeoJSON oficial dos estados e renderizar mapa + tabela de `% Share` + gráfico de barras por UF.

[Voltar ao Sumário](#sumário)

---

### 4.9 forecast_ds.py

- **Calendário operacional (Seg–Sáb):** `_gerar_dias_uteis_periodo` e `_gerar_proximos_n_dias_uteis` excluem domingos (`weekday() == 6`).
- **Cinco modelos em `_treinar_e_prever_datas`:**
  1. **OLS (`np.polyfit(t, y, 1)`):** tendência linear de longo prazo.
  2. **Ridge (L2) + Sazonalidade Semanal:** resolve `(X^T X + lambda * I) * beta = X^T y` com `lam = 1.5` (sem penalizar o intercepto) e variáveis indicadoras para os dias operacionais da semana.
  3. **Polinomial Grau 2 Amortecido:** aplica amortecimento (`0.65`) no deslocamento futuro para conter extrapolação quadrática.
  4. **Suavização Exponencial Dupla (Holt):** usa `alpha=0.35`, `beta_h=0.12` e damping `phi=0.92`.
  5. **Ensemble Ponderado:** combina `0.30 * OLS + 0.35 * Ridge + 0.15 * Poly + 0.20 * Holt`.

```python
fit_ens = 0.30 * fit_ols + 0.35 * fit_ridge + 0.15 * fit_poly + 0.20 * fit_holt
pred_ens = np.maximum(
    0.30 * pred_ols + 0.35 * pred_ridge + 0.15 * pred_poly + 0.20 * pred_holt,
    0.0,
)
```

- **Intervalo de confiança e exportação:** calcula margem de ~95% baseada em `RMSE` residual escalado por `sqrt(1 + h/n)` (com fator `0.45`) e gera CSV (`sep=";"`, `utf-8-sig`) via `st.download_button`.
- **Auditoria Previsão X Real (`render_secao_previsao_vs_real`):** treina sobre registros anteriores a `dt_ini` (com fallback caso haja menos de 6 dias), calcula diferença (`Real - Previsto`), placar diário de superação e aderência média (`max(0, 100 - MAPE)`).

[Voltar ao Sumário](#sumário)

---

## 5. Padrões, Fórmulas e Truques Reutilizáveis

<details>
<summary><strong>1. Anti-sobreposição de rótulos em gráficos mistos (Plotly)</strong></summary>

- Coloque valores das barras em `textposition="inside"` quando houver linha sobreposta no mesmo gráfico.
- Aplique amostragem de rótulos conforme a quantidade de pontos no eixo X (ex.: todos até 8 pontos, a cada 2 até 14, a cada 3 acima disso).
- Use `secondary_y=True` para séries de menor magnitude (ex.: Devoluções ou Backlog), evitando que fiquem achatadas na base.

</details>

<details>
<summary><strong>2. Reduzir falsos negativos em rankings B2B</strong></summary>

- Evite filtrar nomes apenas por tamanho de string ou regex genérica.
- Priorize uma lista explícita de instituições homônimas (`EMPRESAS_HOMONIMAS_PF`) antes de checar prenomes.

</details>

<details>
<summary><strong>3. Séries operacionais com sazonalidade semanal</strong></summary>

- Combine tendência regularizada (`Ridge`) com dummies de dia da semana e compare sempre contra um `Ensemble` antes de adotar um modelo isolado.

</details>

[Voltar ao Sumário](#sumário)

---

## 6. Estrutura do Repositório

```text
.
├── app.py
├── ui_config.py
├── kpis.py
├── charts_faturamento.py
├── charts_producao.py
├── charts_frete.py
├── expedicao_geral.py
├── sla_farol.py
├── tables.py
├── forecast_ds.py
├── utils/
│   └── loader.py
└── data/
    ├── ExpedicaoGeral.xlsx
    └── SLA.xls
```

[Voltar ao Sumário](#sumário)

---

## 7. Instalação e Execução

```bash
# 1. Clonar o repositório
git clone https://github.com/Retr00-Br/<nome-do-repositorio>.git
cd <nome-do-repositorio>

# 2. Criar e ativar ambiente virtual
python -m venv .venv
# Windows:
.venv\Scripts\activate
# Linux / macOS:
source .venv/bin/activate

# 3. Instalar dependências
pip install streamlit pandas numpy plotly openpyxl xlrd

# 4. Executar a aplicação
streamlit run app.py
```

[Voltar ao Sumário](#sumário)

---

## 8. Autor

<div align="center">

**Pedro Barbosa de Andrade**  
[GitHub @Retr00-Br](https://github.com/Retr00-Br)

</div>
