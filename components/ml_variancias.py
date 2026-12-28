import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st


def _fmt_brl(val: float) -> str:
    sinal = "-" if val < 0 else ""
    return f"{sinal}R$ {abs(val):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def _analisar_variancia_kpi(serie: np.ndarray, datas: pd.Series) -> dict:
    """Calcula variância, CV%, tendência (OLS) e anomalias via Z-Score Robusto (MAD)."""
    y = np.asarray(serie, dtype=float)
    n = len(y)
    if n < 3:
        return {
            "media": float(np.mean(y)) if n else 0.0,
            "std": 0.0,
            "cv_pct": 0.0,
            "slope": 0.0,
            "r2": 0.0,
            "z_scores": np.zeros(n),
            "anomalias_mask": np.zeros(n, dtype=bool),
        }

    media = float(np.mean(y))
    std = float(np.std(y, ddof=1))
    cv_pct = (std / media * 100.0) if media > 0 else 0.0

    # Tendência OLS
    t = np.arange(n, dtype=float)
    slope, intercept = np.polyfit(t, y, 1)
    y_hat = intercept + slope * t
    ss_res = float(np.sum((y - y_hat) ** 2))
    ss_tot = float(np.sum((y - media) ** 2))
    r2 = (1.0 - ss_res / ss_tot) if ss_tot > 0 else 0.0

    # Z-Score Robusto baseado na Mediana e MAD (Median Absolute Deviation)
    mediana = float(np.median(y))
    mad = float(np.median(np.abs(y - mediana)))
    if mad > 0:
        z_scores = 0.6745 * (y - mediana) / mad
    else:
        z_scores = (y - media) / std if std > 0 else np.zeros(n)

    anomalias_mask = np.abs(z_scores) > 2.5

    return {
        "media": media,
        "std": std,
        "cv_pct": cv_pct,
        "slope": float(slope),
        "r2": max(0.0, min(1.0, r2)),
        "z_scores": z_scores,
        "anomalias_mask": anomalias_mask,
    }


def render_secao_ml_variancias(df_diario: pd.DataFrame):
    st.markdown("## 🤖 Inteligência Operacional — ML de Variâncias & Anomalias dos KPIs")
    st.caption(
        "Modelo estatístico embutido para medir a volatilidade (Coeficiente de Variação), "
        "detectar dias atípicos (Z-Score Robusto / MAD) e identificar quais métricas mais impactam a variância do resultado."
    )

    if df_diario is None or df_diario.empty:
        st.info("Aguardando carregamento de dados para análise de variâncias.")
        return

    df = df_diario.copy()
    df["DATA"] = pd.to_datetime(df["DATA"], errors="coerce").dt.normalize()
    df = df.dropna(subset=["DATA"]).sort_values("DATA").reset_index(drop=True)
    df = df[df["DATA"].dt.strftime("%d/%m") != "02/01"].reset_index(drop=True)

    col_fat_liq = (
        "Todas as Unidades (Geral)_Liq"
        if "Todas as Unidades (Geral)_Liq" in df.columns
        else "Todas as Unidades (Geral)_Fat"
    )

    kpis_disponiveis = {
        "💰 Valor Carregado / Expedido (Vl.NF)": ("Valor_Expedido", True),
        "💵 Faturamento Líquido (R$)": (col_fat_liq, True),
        "📦 Notas Realizadas (PVs)": ("Notas_Realizadas", False),
        "🚚 Volume Expedido (NFs)": ("Total_Expedidos", False),
        "🔴 Backlog Operacional": ("Backlog", False),
        "💸 Custo de Frete Terceirizado (R$)": ("Total_Frete", True),
    }
    kpis_validos = {k: v for k, v in kpis_disponiveis.items() if v[0] in df.columns and df[v[0]].sum() > 0}

    if not kpis_validos:
        st.warning("Nenhuma série numérica ativa encontrada para modelagem de variância.")
        return

    col_sel1, col_sel2 = st.columns([2, 1.2])
    with col_sel1:
        kpi_nome = st.selectbox("🎯 Selecione o KPI para Diagnóstico de Variância:", list(kpis_validos.keys()), key="ml_var_kpi_sel")
    with col_sel2:
        limiar_z = st.slider("🎚️ Sensibilidade de Anomalia (|Z-Score|):", 1.5, 4.0, 2.5, 0.1, key="ml_var_z_limiar")

    col_alvo, is_moeda = kpis_validos[kpi_nome]
    df_sub = df[df[col_alvo] > 0].copy().reset_index(drop=True)
    if len(df_sub) < 4:
        st.info("São necessários pelo menos 4 dias com movimento para analisar a variância deste KPI.")
        return

    res = _analisar_variancia_kpi(df_sub[col_alvo].values, df_sub["DATA"])
    anomalias = np.abs(res["z_scores"]) > limiar_z
    qtd_anomalias = int(np.sum(anomalias))

    fmt = _fmt_brl if is_moeda else (lambda v: f"{v:,.1f}".replace(",", "."))

    # Cards de diagnóstico
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("📊 Média Diária", fmt(res["media"]))
    c2.metric("📏 Desvio Padrão (σ)", fmt(res["std"]), delta=f"CV: {res['cv_pct']:.1f}%", delta_color="off")
    c3.metric(
        "📈 Tendência Diária (OLS)",
        fmt(res["slope"]),
        delta=f"Aderência R²: {res['r2'] * 100:.1f}%",
        delta_color="normal" if res["slope"] >= 0 else "inverse",
    )
    c4.metric(
        "🚨 Dias Atípicos (Anomalias)",
        f"{qtd_anomalias} dia(s)",
        delta=f"De {len(df_sub)} dias analisados",
        delta_color="inverse" if qtd_anomalias > 0 else "normal",
    )

    # Gráfico de Controle Estatístico (Média ± 2σ) com Destaque de Anomalias
    st.markdown(f"#### 📉 Carta de Controle Estatístico & Detecção de Anomalias — {kpi_nome}")
    x_str = df_sub["DATA"].dt.strftime("%d/%m/%Y").tolist()
    y_vals = df_sub[col_alvo].values

    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=x_str,
            y=y_vals,
            mode="lines+markers",
            name="Valor Diário",
            line=dict(color="#1f77b4", width=2.2),
            marker=dict(size=6, color="#1f77b4"),
        )
    )
    fig.add_hline(y=res["media"], line_dash="dash", line_color="#16a34a", annotation_text="Média")
    fig.add_hline(y=res["media"] + 2 * res["std"], line_dash="dot", line_color="#dc2626", annotation_text="+2σ")
    fig.add_hline(y=max(0.0, res["media"] - 2 * res["std"]), line_dash="dot", line_color="#dc2626", annotation_text="-2σ")

    if qtd_anomalias > 0:
        fig.add_trace(
            go.Scatter(
                x=[x_str[i] for i in range(len(x_str)) if anomalias[i]],
                y=y_vals[anomalias],
                mode="markers",
                name="Anomalia Detectada",
                marker=dict(size=12, color="#dc2626", symbol="diamond", line=dict(width=1.5, color="#000000")),
            )
        )

    fig.update_layout(
        template="plotly_white",
        height=440,
        margin=dict(l=45, r=30, t=40, b=55),
        xaxis=dict(type="category", tickangle=-35),
        yaxis=dict(title=f"<b>{kpi_nome}</b>", gridcolor="#e9ecef"),
        legend=dict(orientation="h", y=1.12, x=0, xanchor="left"),
    )
    st.plotly_chart(fig, use_container_width=True)

    # Tabela de Variância de Todos os Drivers (Correlação com o KPI selecionado)
    st.markdown("---")
    st.markdown(f"#### 🔗 Drivers de Variância — O que mais explica as oscilações de {kpi_nome}?")

    correlacoes = []
    for nome_d, (col_d, _) in kpis_validos.items():
        if col_d == col_alvo:
            continue
        corr = float(df_sub[col_alvo].corr(df_sub[col_d]))
        if np.isnan(corr):
            corr = 0.0
        correlacoes.append({"Indicador (Driver)": nome_d, "Correlação (Pearson r)": round(corr, 3), "Força (r² %)": round((corr ** 2) * 100, 1)})

    if correlacoes:
        df_corr = pd.DataFrame(correlacoes).sort_values("Força (r² %)", ascending=False).reset_index(drop=True)
        st.dataframe(df_corr, use_container_width=True, hide_index=True)