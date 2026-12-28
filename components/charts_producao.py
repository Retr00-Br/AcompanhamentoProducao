import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st


def _fmt_brl(val: float) -> str:
    sinal = "-" if val < 0 else ""
    return f"{sinal}R$ {abs(val):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def _fmt_brl_compacto(val: float) -> str:
    sinal = "-" if val < 0 else ""
    abs_v = abs(val)
    if abs_v >= 1_000_000:
        return f"{sinal}R$ {abs_v / 1_000_000:,.2f}M".replace(".", ",")
    if abs_v >= 1_000:
        return f"{sinal}R$ {abs_v / 1_000:,.1f}k".replace(".", ",")
    return _fmt_brl(val)


def render_graficos_producao(
    df_filtrado: pd.DataFrame,
    col_fat_ativa: str,
    unidade_selecionada: str,
    df_base_completo: pd.DataFrame = None,
):
    if df_filtrado is None or df_filtrado.empty:
        st.info("Sem dados de produção e expedição para o período selecionado.")
        return

    df_p = df_filtrado.copy()
    df_p["DATA"] = pd.to_datetime(df_p["DATA"]).dt.normalize()

    if "Valor_Expedido" not in df_p.columns:
        df_p["Valor_Expedido"] = 0.0

    mask_dados_prod = (
        (df_p.get("Notas_Realizadas", 0) > 0)
        | (df_p.get("Saudavel", 0) > 0)
        | (df_p.get("Backlog", 0) > 0)
        | (df_p.get("Total_Expedidos", 0) > 0)
        | (df_p.get("Valor_Expedido", 0) > 0)
    )

    if mask_dados_prod.any():
        data_inicio_real = df_p.loc[mask_dados_prod, "DATA"].min()
        data_fim_real = df_p.loc[mask_dados_prod, "DATA"].max()
        df_p = df_p[(df_p["DATA"] >= data_inicio_real) & (df_p["DATA"] <= data_fim_real)].copy().reset_index(drop=True)
    else:
        st.info("Sem registros de produção ou expedição no intervalo selecionado.")
        return

    df_p["Data_Str"] = df_p["DATA"].dt.strftime("%d/%m")

    # =========================================================================
    # 1. PRODUÇÃO DIÁRIA ISOLADA: NOTAS SAUDÁVEIS VS. BACKLOG
    # =========================================================================
    st.markdown("---")
    st.markdown("### 🏭 Produção Diária Isolada: Notas Saudáveis vs. Backlog")

    fig_sb = go.Figure()

    fig_sb.add_trace(
        go.Bar(
            x=df_p["Data_Str"],
            y=df_p["Saudavel"],
            name="Notas Saudáveis",
            marker=dict(color="#2ca02c", line=dict(color="#000000", width=0.8)),
            text=[str(int(v)) if v > 0 else "" for v in df_p["Saudavel"]],
            textposition="outside",
            textfont=dict(size=10, color="#000000", family="Arial Black"),
            cliponaxis=False,
            hovertemplate="<b>Data: %{x}</b><br>Notas Saudáveis: %{y}<extra></extra>",
        )
    )

    fig_sb.add_trace(
        go.Bar(
            x=df_p["Data_Str"],
            y=df_p["Backlog"],
            name="Backlog",
            marker=dict(color="#d62728", line=dict(color="#000000", width=0.8)),
            text=[str(int(v)) if v > 0 else "" for v in df_p["Backlog"]],
            textposition="outside",
            textfont=dict(size=10, color="#d62728", family="Arial Black"),
            cliponaxis=False,
            hovertemplate="<b>Data: %{x}</b><br>Backlog: %{y}<extra></extra>",
        )
    )

    max_sb = max(df_p["Saudavel"].max(), df_p["Backlog"].max(), 10)

    fig_sb.update_layout(
        template="plotly_white",
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#000000", size=12, family="Arial"),
        margin=dict(l=50, r=30, t=50, b=60),
        height=460,
        barmode="group",
        bargap=0.20,
        yaxis=dict(
            title=dict(text="<b>Volume de Notas</b>", font=dict(size=13, color="#000000")),
            showgrid=True,
            gridcolor="#e9ecef",
            range=[0, max_sb * 1.25],
        ),
        xaxis=dict(type="category", tickangle=-45, tickfont=dict(size=11, color="#000000")),
        legend=dict(orientation="h", y=1.12, x=1, xanchor="right", font=dict(size=12, color="#000000")),
    )

    st.plotly_chart(fig_sb, use_container_width=True)

    # =========================================================================
    # 2. RELAÇÃO DIÁRIA: NOTAS REALIZADAS VS. VOLUME EXPEDIDO
    # =========================================================================
    st.markdown("---")
    st.markdown("### 📊 Relação Diária: Notas Realizadas vs. Volume Expedido")

    fig_exp = go.Figure()

    fig_exp.add_trace(
        go.Bar(
            x=df_p["Data_Str"],
            y=df_p["Notas_Realizadas"],
            name="Notas Realizadas (PVs)",
            marker=dict(color="#1f77b4", line=dict(color="#000000", width=0.8)),
            text=[str(int(v)) if v > 0 else "" for v in df_p["Notas_Realizadas"]],
            textposition="outside",
            textfont=dict(size=10, color="#000000", family="Arial Black"),
            cliponaxis=False,
            hovertemplate="<b>Data: %{x}</b><br>Notas Realizadas: %{y}<extra></extra>",
        )
    )

    fig_exp.add_trace(
        go.Bar(
            x=df_p["Data_Str"],
            y=df_p["Total_Expedidos"],
            name="Volume Expedido",
            marker=dict(color="#ff7f0e", line=dict(color="#000000", width=0.8)),
            text=[str(int(v)) if v > 0 else "" for v in df_p["Total_Expedidos"]],
            textposition="outside",
            textfont=dict(size=10, color="#000000", family="Arial Black"),
            cliponaxis=False,
            hovertemplate="<b>Data: %{x}</b><br>Volume Expedido: %{y}<extra></extra>",
        )
    )

    max_exp = max(df_p["Notas_Realizadas"].max(), df_p["Total_Expedidos"].max(), 10)

    fig_exp.update_layout(
        template="plotly_white",
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#000000", size=12, family="Arial"),
        margin=dict(l=50, r=30, t=50, b=60),
        height=460,
        barmode="group",
        bargap=0.20,
        yaxis=dict(
            title=dict(text="<b>Volume de Pedidos / Notas</b>", font=dict(size=13, color="#000000")),
            showgrid=True,
            gridcolor="#e9ecef",
            range=[0, max_exp * 1.25],
        ),
        xaxis=dict(type="category", tickangle=-45, tickfont=dict(size=11, color="#000000")),
        legend=dict(orientation="h", y=1.12, x=1, xanchor="right", font=dict(size=12, color="#000000")),
    )

    st.plotly_chart(fig_exp, use_container_width=True)

    # =========================================================================
    # 3. NOVOS GRÁFICOS DIÁRIOS: VALOR EMBARCADO (Vl.NF) & QTD X VALOR
    # =========================================================================
    df_val = df_p[(df_p["Valor_Expedido"] > 0) | (df_p["Total_Expedidos"] > 0)].copy().reset_index(drop=True)
    if not df_val.empty:
        n_val = len(df_val)
        # Alterna rótulos se houver muitos dias no calendário para manter legibilidade
        passo_val = 1 if n_val <= 15 else (2 if n_val <= 30 else 3)

        # 3A) Valor Embarcado por Dia
        st.markdown("---")
        st.markdown("### 💰 Valor Embarcado por Dia (Vl.NF)")

        textos_val_dia = [
            _fmt_brl_compacto(v) if (v > 0 and (i % passo_val == 0 or i == n_val - 1)) else ""
            for i, v in enumerate(df_val["Valor_Expedido"])
        ]
        max_val_dia = max(float(df_val["Valor_Expedido"].max()), 100.0)

        fig_val_dia = go.Figure(
            go.Bar(
                x=df_val["Data_Str"],
                y=df_val["Valor_Expedido"],
                name="Valor Embarcado (R$)",
                marker=dict(color="#16a34a", line=dict(color="#000000", width=0.8)),
                text=textos_val_dia,
                textposition="outside",
                textfont=dict(size=9, color="#000000", family="Arial Black"),
                cliponaxis=False,
                hovertemplate="<b>Data: %{x}</b><br>Valor Embarcado: R$ %{y:,.2f}<extra></extra>",
            )
        )
        fig_val_dia.update_layout(
            template="plotly_white",
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#000000", size=12, family="Arial"),
            margin=dict(l=55, r=30, t=50, b=60),
            height=450,
            yaxis=dict(
                title=dict(text="<b>Valor Embarcado (R$)</b>", font=dict(size=13, color="#000000")),
                showgrid=True,
                gridcolor="#e9ecef",
                range=[0, max_val_dia * 1.26],
            ),
            xaxis=dict(type="category", tickangle=-45, tickfont=dict(size=10, color="#000000")),
            legend=dict(orientation="h", y=1.12, x=1, xanchor="right", font=dict(size=12, color="#000000")),
        )
        st.plotly_chart(fig_val_dia, use_container_width=True)

        # 3B) Quantidade de Notas Embarcadas X Valor Embarcado por Dia (Eixo Duplo)
        st.markdown("---")
        st.markdown("### 🚚 Relação Diária: Quantidade de Notas Embarcadas x Valor Embarcado (R$)")

        fig_qv = make_subplots(specs=[[{"secondary_y": True}]])

        txt_qtd_qv = [
            f"{int(v)}" if (v > 0 and (i % passo_val == 0 or i == n_val - 1)) else ""
            for i, v in enumerate(df_val["Total_Expedidos"])
        ]
        txt_val_qv = [
            _fmt_brl_compacto(v) if (v > 0 and (i % passo_val == 0 or i == n_val - 1)) else ""
            for i, v in enumerate(df_val["Valor_Expedido"])
        ]

        fig_qv.add_trace(
            go.Bar(
                x=df_val["Data_Str"],
                y=df_val["Total_Expedidos"],
                name="Qtd. Notas Embarcadas",
                marker=dict(color="#ff7f0e", line=dict(color="#000000", width=0.8)),
                text=txt_qtd_qv,
                textposition="inside",
                insidetextanchor="end",
                textfont=dict(size=9, color="#ffffff", family="Arial Black"),
                cliponaxis=False,
                hovertemplate="<b>Data: %{x}</b><br>Notas Embarcadas: %{y:,.0f}<extra></extra>",
            ),
            secondary_y=False,
        )

        fig_qv.add_trace(
            go.Scatter(
                x=df_val["Data_Str"],
                y=df_val["Valor_Expedido"],
                mode="lines+markers+text" if n_val <= 20 else "lines+markers",
                name="Valor Embarcado (R$ — Eixo Dir.)",
                line=dict(color="#15803d", width=2.8),
                marker=dict(size=6 if n_val <= 20 else 4, color="#15803d"),
                text=txt_val_qv,
                textposition="top center",
                textfont=dict(size=9, color="#15803d", family="Arial Black"),
                cliponaxis=False,
                hovertemplate="<b>Data: %{x}</b><br>Valor Embarcado: R$ %{y:,.2f}<extra></extra>",
            ),
            secondary_y=True,
        )

        max_qtd_qv = max(float(df_val["Total_Expedidos"].max()), 10.0)
        fig_qv.update_layout(
            template="plotly_white",
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#000000", size=12, family="Arial"),
            margin=dict(l=50, r=55, t=55, b=60),
            height=470,
            hovermode="x unified",
            xaxis=dict(type="category", tickangle=-45, tickfont=dict(size=10, color="#000000")),
            legend=dict(orientation="h", y=1.14, x=0.0, xanchor="left", font=dict(size=11, color="#000000")),
        )
        fig_qv.update_yaxes(
            title_text="<b>Qtd. Notas Embarcadas</b>",
            showgrid=True,
            gridcolor="#e9ecef",
            range=[0, max_qtd_qv * 1.25],
            secondary_y=False,
        )
        fig_qv.update_yaxes(
            title_text="<b>Valor Embarcado (R$)</b>",
            showgrid=False,
            range=[0, max_val_dia * 1.28],
            secondary_y=True,
        )
        st.plotly_chart(fig_qv, use_container_width=True)

    # =========================================================================
    # 4. VISÃO CONSOLIDADA MENSAL (INCLUINDO VALOR EMBARCADO)
    # =========================================================================
    df_m_src = df_base_completo.copy() if (df_base_completo is not None and not df_base_completo.empty) else df_p.copy()
    df_m_src["DATA"] = pd.to_datetime(df_m_src["DATA"]).dt.normalize()
    df_m_src["Mes_Ano"] = df_m_src["DATA"].dt.strftime("%Y-%m")
    if "Valor_Expedido" not in df_m_src.columns:
        df_m_src["Valor_Expedido"] = 0.0

    df_mensal_prod = (
        df_m_src.groupby("Mes_Ano", as_index=False)[
            ["Saudavel", "Backlog", "Notas_Realizadas", "Total_Expedidos", "Valor_Expedido"]
        ]
        .sum()
        .sort_values("Mes_Ano")
        .reset_index(drop=True)
    )
    df_mensal_prod = df_mensal_prod[
        (df_mensal_prod["Saudavel"] > 0)
        | (df_mensal_prod["Backlog"] > 0)
        | (df_mensal_prod["Notas_Realizadas"] > 0)
        | (df_mensal_prod["Total_Expedidos"] > 0)
        | (df_mensal_prod["Valor_Expedido"] > 0)
    ].reset_index(drop=True)

    if not df_mensal_prod.empty:
        st.markdown("---")
        col_m1, col_m2 = st.columns(2)

        with col_m1:
            st.markdown("### 📅 Total Mensal: Notas Saudáveis vs. Backlog")
            fig_m_sb = go.Figure()
            fig_m_sb.add_trace(
                go.Bar(
                    x=df_mensal_prod["Mes_Ano"],
                    y=df_mensal_prod["Saudavel"],
                    name="Notas Saudáveis",
                    marker=dict(color="#2ca02c", line=dict(color="#000000", width=0.8)),
                    text=[f"{int(v):,}".replace(",", ".") if v > 0 else "" for v in df_mensal_prod["Saudavel"]],
                    textposition="outside",
                    textfont=dict(size=10, color="#000000", family="Arial Black"),
                    cliponaxis=False,
                    hovertemplate="<b>Mês: %{x}</b><br>Saudáveis: %{y}<extra></extra>",
                )
            )
            fig_m_sb.add_trace(
                go.Bar(
                    x=df_mensal_prod["Mes_Ano"],
                    y=df_mensal_prod["Backlog"],
                    name="Backlog",
                    marker=dict(color="#d62728", line=dict(color="#000000", width=0.8)),
                    text=[f"{int(v):,}".replace(",", ".") if v > 0 else "" for v in df_mensal_prod["Backlog"]],
                    textposition="outside",
                    textfont=dict(size=10, color="#d62728", family="Arial Black"),
                    cliponaxis=False,
                    hovertemplate="<b>Mês: %{x}</b><br>Backlog: %{y}<extra></extra>",
                )
            )
            max_m_sb = max(df_mensal_prod["Saudavel"].max(), df_mensal_prod["Backlog"].max(), 10)
            fig_m_sb.update_layout(
                template="plotly_white",
                plot_bgcolor="rgba(0,0,0,0)",
                paper_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#000000", size=12, family="Arial"),
                height=440,
                margin=dict(l=40, r=25, t=55, b=45),
                barmode="group",
                bargap=0.25,
                yaxis=dict(
                    title=dict(text="<b>Total Mensal de Notas</b>", font=dict(size=12, color="#000000")),
                    showgrid=True,
                    gridcolor="#e9ecef",
                    range=[0, max_m_sb * 1.26],
                ),
                xaxis=dict(type="category", tickfont=dict(size=11, color="#000000")),
                legend=dict(orientation="h", y=1.14, x=1, xanchor="right", font=dict(size=11, color="#000000")),
            )
            st.plotly_chart(fig_m_sb, use_container_width=True)

        with col_m2:
            st.markdown("### 📅 Total Mensal: Notas Realizadas, Volume Expedido & Valor Embarcado")
            fig_m_exp = make_subplots(specs=[[{"secondary_y": True}]])

            fig_m_exp.add_trace(
                go.Bar(
                    x=df_mensal_prod["Mes_Ano"],
                    y=df_mensal_prod["Notas_Realizadas"],
                    name="Notas Realizadas (PVs)",
                    marker=dict(color="#1f77b4", line=dict(color="#000000", width=0.8)),
                    text=[f"{int(v):,}".replace(",", ".") if v > 0 else "" for v in df_mensal_prod["Notas_Realizadas"]],
                    textposition="inside",
                    insidetextanchor="middle",
                    textfont=dict(size=10, color="#ffffff", family="Arial Black"),
                    cliponaxis=False,
                    hovertemplate="<b>Mês: %{x}</b><br>Notas Realizadas: %{y:,.0f}<extra></extra>",
                ),
                secondary_y=False,
            )
            fig_m_exp.add_trace(
                go.Bar(
                    x=df_mensal_prod["Mes_Ano"],
                    y=df_mensal_prod["Total_Expedidos"],
                    name="Volume Expedido",
                    marker=dict(color="#ff7f0e", line=dict(color="#000000", width=0.8)),
                    text=[f"{int(v):,}".replace(",", ".") if v > 0 else "" for v in df_mensal_prod["Total_Expedidos"]],
                    textposition="inside",
                    insidetextanchor="middle",
                    textfont=dict(size=10, color="#ffffff", family="Arial Black"),
                    cliponaxis=False,
                    hovertemplate="<b>Mês: %{x}</b><br>Volume Expedido: %{y:,.0f}<extra></extra>",
                ),
                secondary_y=False,
            )
            fig_m_exp.add_trace(
                go.Scatter(
                    x=df_mensal_prod["Mes_Ano"],
                    y=df_mensal_prod["Valor_Expedido"],
                    mode="lines+markers+text",
                    name="Valor Embarcado (R$ — Eixo Dir.)",
                    line=dict(color="#15803d", width=3.2),
                    marker=dict(size=9, symbol="diamond", color="#15803d"),
                    text=[_fmt_brl_compacto(v) if v > 0 else "" for v in df_mensal_prod["Valor_Expedido"]],
                    textposition="top center",
                    textfont=dict(size=10, color="#15803d", family="Arial Black"),
                    cliponaxis=False,
                    hovertemplate="<b>Mês: %{x}</b><br>Valor Embarcado: R$ %{y:,.2f}<extra></extra>",
                ),
                secondary_y=True,
            )

            max_m_exp = max(df_mensal_prod["Notas_Realizadas"].max(), df_mensal_prod["Total_Expedidos"].max(), 10)
            max_m_val = max(float(df_mensal_prod["Valor_Expedido"].max()), 100.0)

            fig_m_exp.update_layout(
                template="plotly_white",
                plot_bgcolor="rgba(0,0,0,0)",
                paper_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#000000", size=12, family="Arial"),
                height=440,
                margin=dict(l=40, r=55, t=55, b=45),
                barmode="group",
                bargap=0.25,
                hovermode="x unified",
                xaxis=dict(type="category", tickfont=dict(size=11, color="#000000")),
                legend=dict(orientation="h", y=1.18, x=0.0, xanchor="left", font=dict(size=10, color="#000000")),
            )
            fig_m_exp.update_yaxes(
                title_text="<b>Total Mensal (Pedidos / Notas)</b>",
                showgrid=True,
                gridcolor="#e9ecef",
                range=[0, max_m_exp * 1.28],
                secondary_y=False,
            )
            fig_m_exp.update_yaxes(
                title_text="<b>Valor Embarcado (R$)</b>",
                showgrid=False,
                range=[0, max_m_val * 1.32],
                secondary_y=True,
            )
            st.plotly_chart(fig_m_exp, use_container_width=True)