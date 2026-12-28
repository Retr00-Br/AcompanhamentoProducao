import io
import os
import pandas as pd
import streamlit as st
from cryptography.fernet import Fernet


FILIAL_EXP_LABELS = {
    "101": "0101 - Matriz",
    "102": "0102 - Filial RJ",
    "103": "0103 - Filial CP",
    "104": "0104 - Filial SBC",
    "106": "0106 - Filial 106",
}


def _normalizar_filial_exp(val) -> str:
    s = str(val).strip()
    if s.endswith(".0"):
        s = s[:-2]
    s_clean = s.lstrip("0")
    return FILIAL_EXP_LABELS.get(s_clean, f"{s.zfill(4)} - Filial {s_clean}")


def _get_fernet() -> Fernet | None:
    """Recupera a chave de descriptografia via st.secrets ou variável de ambiente."""
    chave = None
    try:
        if "DATA_ENCRYPTION_KEY" in st.secrets:
            chave = str(st.secrets["DATA_ENCRYPTION_KEY"]).strip()
    except Exception:
        pass

    if not chave:
        chave = os.environ.get("DATA_ENCRYPTION_KEY", "").strip()

    if not chave:
        return None

    try:
        return Fernet(chave.encode("utf-8"))
    except Exception:
        return None


def _read_file_buffer(filepath: str) -> io.BytesIO | str:
    """
    Se o arquivo terminar em '.enc', descriptografa em memória e retorna BytesIO.
    Caso contrário, retorna o próprio caminho do arquivo local.
    """
    if not filepath:
        return ""

    if filepath.endswith(".enc"):
        fernet = _get_fernet()
        if fernet is None:
            st.error("🔑 Chave 'DATA_ENCRYPTION_KEY' não configurada nos Secrets/variáveis de ambiente.")
            return ""
        with open(filepath, "rb") as f:
            dados_enc = f.read()
        dados_claros = fernet.decrypt(dados_enc)
        return io.BytesIO(dados_claros)

    return filepath


def _resolver_caminho(nome_arquivo_base: str) -> str:
    """
    Prioriza o arquivo criptografado (.enc) se existir; caso contrário, busca o arquivo em claro local.
    """
    candidatos = [
        os.path.join("./data/", nome_arquivo_base + ".enc"),
        os.path.join("./data/", nome_arquivo_base),
        nome_arquivo_base + ".enc",
        nome_arquivo_base,
    ]
    for c in candidatos:
        if os.path.exists(c):
            return c
    return ""


def get_data_filepath(filename: str) -> str:
    """Localiza o arquivo (.enc ou original) na pasta ./data/ ou na raiz do projeto."""
    return _resolver_caminho(filename)


def get_frete_filepath() -> str:
    """Localiza a planilha de Custo de Fretes (.enc ou .xlsx) mais recente em ./data/ ou na raiz."""
    candidatos = []
    for folder in ["./data/", "."]:
        if os.path.exists(folder):
            for fname in os.listdir(folder):
                if fname.startswith("~$"):
                    continue
                fname_clean = fname[:-4] if fname.endswith(".enc") else fname
                if "FRETE" in fname_clean.upper() and fname_clean.lower().endswith(".xlsx"):
                    full_path = os.path.join(folder, fname)
                    # Prioriza .enc em caso de empate de timestamp
                    prioridade = 1 if fname.endswith(".enc") else 0
                    candidatos.append((os.path.getmtime(full_path), prioridade, full_path))

    if not candidatos:
        return ""

    candidatos.sort(key=lambda x: (x[0], x[1]), reverse=True)
    return candidatos[0][2]


def get_sla_filepath() -> str:
    """Localiza o arquivo SLA (.enc, .xls, .xlsx ou .csv) em ./data/ ou na raiz."""
    candidatos = []
    for folder in ["./data/", "."]:
        if os.path.exists(folder):
            for fname in os.listdir(folder):
                if fname.startswith("~$"):
                    continue
                fname_clean = fname[:-4] if fname.endswith(".enc") else fname
                if "SLA" in fname_clean.upper() and fname_clean.lower().endswith((".xls", ".xlsx", ".csv")):
                    full_path = os.path.join(folder, fname)
                    prioridade = 1 if fname.endswith(".enc") else 0
                    candidatos.append((os.path.getmtime(full_path), prioridade, full_path))

    if not candidatos:
        return ""

    candidatos.sort(key=lambda x: (x[0], x[1]), reverse=True)
    return candidatos[0][2]


def _get_files_signature() -> str:
    """Gera assinatura baseada no timestamp e tamanho dos arquivos de dados (.enc e planilhas)."""
    sigs = []
    for folder in ["./data/", "."]:
        if os.path.exists(folder):
            for fname in sorted(os.listdir(folder)):
                if fname.startswith("~$"):
                    continue
                if fname.lower().endswith((".xlsx", ".xls", ".csv", ".enc")):
                    fp = os.path.join(folder, fname)
                    sigs.append(f"{fp}:{os.path.getmtime(fp)}:{os.path.getsize(fp)}")
    return "|".join(sigs)


@st.cache_data(ttl=60, show_spinner=False)
def load_dados_producao(_sig: str = "") -> pd.DataFrame:
    """Carrega a base oficial de Produção garantindo sincronia total com LimpezaDados."""
    filepath = get_data_filepath("DadosProducao.xlsx")
    if not filepath:
        return pd.DataFrame()

    try:
        buf = _read_file_buffer(filepath)
        if not buf:
            return pd.DataFrame()
        excel = pd.ExcelFile(buf)
        sheets = excel.sheet_names

        if "LimpezaDados" in sheets:
            df_limpeza = pd.read_excel(excel, sheet_name="LimpezaDados")
        elif "DadosBrutos" in sheets:
            df_b = pd.read_excel(excel, sheet_name="DadosBrutos")
            df_limpeza = df_b.groupby("DATA")["PV"].count().reset_index(name="Quantidade")
        else:
            return pd.DataFrame()

        df_limpeza.columns = [str(c).strip() for c in df_limpeza.columns]
        df_limpeza["DATA"] = pd.to_datetime(df_limpeza["DATA"], errors="coerce").dt.normalize()
        df_limpeza.rename(columns={"Quantidade": "Notas_Realizadas"}, inplace=True)
        df_limpeza["Quantidade"] = df_limpeza["Notas_Realizadas"]

        if "DadosBacklogXSaudavel" in sheets:
            df_bs = pd.read_excel(excel, sheet_name="DadosBacklogXSaudavel")
            df_bs.columns = [str(c).strip() for c in df_bs.columns]
            df_bs["DATA"] = pd.to_datetime(df_bs["DATA"], errors="coerce").dt.normalize()
            df_prod = pd.merge(df_limpeza, df_bs[["DATA", "Saudavel", "Backlog"]], on="DATA", how="outer")
        else:
            df_prod = df_limpeza.copy()
            df_prod["Saudavel"] = 0
            df_prod["Backlog"] = 0

        if "DadosBrutos" in sheets:
            df_brutos = pd.read_excel(excel, sheet_name="DadosBrutos")
            df_brutos.columns = [str(c).strip() for c in df_brutos.columns]
            df_brutos["DATA"] = pd.to_datetime(df_brutos["DATA"], errors="coerce").dt.normalize()
            col_sku = "SKU'S" if "SKU'S" in df_brutos.columns else ("SKUS" if "SKUS" in df_brutos.columns else df_brutos.columns[0])
            df_skus = df_brutos.groupby("DATA")[col_sku].count().reset_index(name="Total_SKUs")
            df_prod = pd.merge(df_prod, df_skus, on="DATA", how="outer")
        else:
            df_prod["Total_SKUs"] = df_prod["Quantidade"]

        for col in ["Quantidade", "Notas_Realizadas", "Saudavel", "Backlog", "Total_SKUs"]:
            df_prod[col] = pd.to_numeric(df_prod[col], errors="coerce").fillna(0)

        return df_prod.dropna(subset=["DATA"]).sort_values("DATA").reset_index(drop=True)

    except Exception as e:
        st.error(f"Erro ao carregar DadosProducao: {e}")
        return pd.DataFrame()


@st.cache_data(ttl=60, show_spinner=False)
def load_pedidos_producao_brutos(_sig: str = "") -> pd.DataFrame:
    """Carrega a aba DadosBrutos de DadosProducao para monitoramento operacional."""
    filepath = get_data_filepath("DadosProducao.xlsx")
    if not filepath:
        return pd.DataFrame()

    try:
        buf = _read_file_buffer(filepath)
        if not buf:
            return pd.DataFrame()
        excel = pd.ExcelFile(buf)
        if "DadosBrutos" not in excel.sheet_names:
            return pd.DataFrame()

        df_b = pd.read_excel(excel, sheet_name="DadosBrutos")
        df_b.columns = [str(c).strip() for c in df_b.columns]
        if "DATA" in df_b.columns:
            df_b["DATA"] = pd.to_datetime(df_b["DATA"], errors="coerce").dt.normalize()
        return df_b.dropna(subset=["DATA"]).sort_values("DATA", ascending=False).reset_index(drop=True)
    except Exception:
        return pd.DataFrame()


@st.cache_data(ttl=60, show_spinner=False)
def load_dados_romaneios(_sig: str = "") -> pd.DataFrame:
    """
    Carrega os volumes expedidos e o Valor Expedido (Vl.NF) de DadosRomaneios.xlsx.
    Se 'Valor Expedido' estiver zerado/vazio em DadosRomaneios, soma 'Vl.NF' da aba 'Romaneios'.
    """
    filepath = get_data_filepath("DadosRomaneios.xlsx")
    if not filepath:
        return pd.DataFrame()

    try:
        buf = _read_file_buffer(filepath)
        if not buf:
            return pd.DataFrame()
        excel = pd.ExcelFile(buf)

        sheet_target = "DadosRomaneios" if "DadosRomaneios" in excel.sheet_names else excel.sheet_names[0]
        df_rom = pd.read_excel(excel, sheet_name=sheet_target)
        df_rom.columns = [str(c).strip() for c in df_rom.columns]

        col_dt = "Dt. Romaneio" if "Dt. Romaneio" in df_rom.columns else df_rom.columns[0]
        col_qtd = "Qtd. Expedição" if "Qtd. Expedição" in df_rom.columns else df_rom.columns[1]
        col_val = next(
            (c for c in df_rom.columns if "VALOR" in c.upper() or "VL." in c.upper() or "VLR" in c.upper()),
            None,
        )

        df_rom.rename(columns={col_dt: "DATA", col_qtd: "Qtd. Expedição"}, inplace=True)
        df_rom["DATA"] = pd.to_datetime(df_rom["DATA"], dayfirst=True, errors="coerce").dt.normalize()
        df_rom["Qtd. Expedição"] = pd.to_numeric(df_rom["Qtd. Expedição"], errors="coerce").fillna(0.0)

        if col_val and col_val in df_rom.columns:
            # Limpa eventual formatação de moeda "R$ 1.234,56"
            s_val = (
                df_rom[col_val]
                .astype(str)
                .str.replace("R$", "", regex=False)
                .str.replace(".", "", regex=False)
                .str.replace(",", ".", regex=False)
                .str.strip()
            )
            df_rom["Valor_Expedido"] = pd.to_numeric(df_rom[col_val], errors="coerce").fillna(
                pd.to_numeric(s_val, errors="coerce")
            ).fillna(0.0)
        else:
            df_rom["Valor_Expedido"] = 0.0

        # Fallback automático: se Valor_Expedido estiver todo zerado e existir a aba 'Romaneios' com 'Vl.NF'
        if df_rom["Valor_Expedido"].sum() == 0 and "Romaneios" in excel.sheet_names:
            df_det = pd.read_excel(excel, sheet_name="Romaneios")
            df_det.columns = [str(c).strip() for c in df_det.columns]
            col_dt_det = next((c for c in df_det.columns if "ROMANEIO" in c.upper() or "DATA" in c.upper()), None)
            col_vl_det = next((c for c in df_det.columns if "VL" in c.upper() and "NF" in c.upper()), None)
            if col_dt_det and col_vl_det:
                df_det["DATA"] = pd.to_datetime(df_det[col_dt_det], dayfirst=True, errors="coerce").dt.normalize()
                df_det["Vl_NF"] = pd.to_numeric(df_det[col_vl_det], errors="coerce").fillna(0.0)
                df_agg_val = df_det.groupby("DATA", as_index=False)["Vl_NF"].sum().rename(
                    columns={"Vl_NF": "Valor_Expedido_Calc"}
                )
                df_rom = pd.merge(df_rom, df_agg_val, on="DATA", how="left")
                df_rom["Valor_Expedido"] = df_rom["Valor_Expedido_Calc"].fillna(0.0)
                df_rom.drop(columns=["Valor_Expedido_Calc"], inplace=True)

        return df_rom.dropna(subset=["DATA"]).sort_values("DATA").reset_index(drop=True)

    except Exception as e:
        st.error(f"Erro ao carregar DadosRomaneios: {e}")
        return pd.DataFrame()


@st.cache_data(ttl=60, show_spinner=False)
def load_expedicao_geral(_sig: str = "") -> pd.DataFrame:
    """Carrega a planilha ExpedicaoGeral (aba Plan1) detalhada por Filial e Cliente."""
    filepath = get_data_filepath("ExpedicaoGeral.xlsx")
    if not filepath:
        return pd.DataFrame()

    try:
        buf = _read_file_buffer(filepath)
        if not buf:
            return pd.DataFrame()
        excel = pd.ExcelFile(buf)
        sheet_target = "Plan1" if "Plan1" in excel.sheet_names else excel.sheet_names[0]
        df = pd.read_excel(excel, sheet_name=sheet_target)
        if df is None or df.empty:
            return pd.DataFrame()

        df.columns = [str(c).strip() for c in df.columns]

        df["DATA"] = pd.to_datetime(df["Dt. Romaneio"], errors="coerce").dt.normalize()
        df["Filial_Nome"] = df["Filial"].apply(_normalizar_filial_exp) if "Filial" in df.columns else "0101 - Matriz"
        df["Cliente"] = (
            df["Nome Fantasia"].fillna("NÃO INFORMADO").astype(str).str.strip().str.upper()
            if "Nome Fantasia" in df.columns
            else "NÃO INFORMADO"
        )
        df["Num.NF"] = (
            df["Num.NF"].astype(str).str.replace(".0", "", regex=False).str.strip()
            if "Num.NF" in df.columns
            else "-"
        )
        df["Num.PV"] = (
            df["Num.PV"].fillna(0).apply(
                lambda x: str(int(float(x))) if str(x).replace(".", "", 1).isdigit() and float(x) > 0 else "-"
            )
            if "Num.PV" in df.columns
            else "-"
        )

        return df.dropna(subset=["DATA"]).sort_values("DATA").reset_index(drop=True)

    except Exception as e:
        st.error(f"Erro ao carregar ExpedicaoGeral: {e}")
        return pd.DataFrame()


@st.cache_data(ttl=60, show_spinner=False)
def load_dados_faturamento(_sig: str = ""):
    """Carrega tanto o Faturamento Bruto por filial quanto o Faturamento Detalhado por Cliente."""
    filepath = get_data_filepath("DadosFaturamento.xlsx")
    if not filepath:
        return pd.DataFrame(), pd.DataFrame()

    try:
        buf = _read_file_buffer(filepath)
        if not buf:
            return pd.DataFrame(), pd.DataFrame()
        excel = pd.ExcelFile(buf)
        df_bruto = pd.read_excel(excel, sheet_name="FaturamentoBruto") if "FaturamentoBruto" in excel.sheet_names else pd.DataFrame()
        df_clientes = (
            pd.read_excel(excel, sheet_name="Faturamento por cliente")
            if "Faturamento por cliente" in excel.sheet_names
            else pd.DataFrame()
        )
        return df_clientes, df_bruto

    except Exception as e:
        st.error(f"Erro ao carregar DadosFaturamento: {e}")
        return pd.DataFrame(), pd.DataFrame()


@st.cache_data(ttl=60, show_spinner=False)
def load_dados_frete(_sig: str = "") -> pd.DataFrame:
    """Lê TODAS as abas da planilha de Custo de Fretes considerando estritamente as colunas A-U (índices 0 a 20)."""
    filepath = get_frete_filepath()
    if not filepath:
        return pd.DataFrame()

    try:
        buf = _read_file_buffer(filepath)
        if not buf:
            return pd.DataFrame()
        todas_abas = pd.read_excel(buf, sheet_name=None)
        dfs_abas = []

        for nome_aba, df_raw in todas_abas.items():
            if df_raw is None or df_raw.empty:
                continue

            df_sheet = df_raw.iloc[:, :21].copy()
            df_sheet.columns = [str(c).strip() for c in df_sheet.columns]

            col_data = None
            col_valor = None
            col_transp = None
            col_nf = None

            for c in df_sheet.columns:
                c_up = c.upper()
                if "EMISSÃO" in c_up or "EMISSAO" in c_up or c_up == "DATA":
                    col_data = c
                elif c_up == "VL. FRETE" or c_up == "VALOR FRETE":
                    col_valor = c
                elif c_up == "TRANSPORTADORA":
                    col_transp = c
                elif c_up in ["VLR_NOTA_FISCAL", "NOTA_FISCAL", "VLR NOTA FISCAL"]:
                    col_nf = c

            if col_valor is None and df_sheet.shape[1] > 2:
                col_valor = df_sheet.columns[2]
            if col_transp is None and df_sheet.shape[1] > 3:
                col_transp = df_sheet.columns[3]
            if col_data is None and df_sheet.shape[1] > 7:
                col_data = df_sheet.columns[7]

            if col_data and col_valor:
                df_temp = pd.DataFrame()
                df_temp["DATA"] = pd.to_datetime(df_sheet[col_data], errors="coerce").dt.normalize()
                df_temp["Valor Total Frete"] = pd.to_numeric(df_sheet[col_valor], errors="coerce").fillna(0.0)
                df_temp["Transportadora"] = (
                    df_sheet[col_transp].astype(str).str.strip().str.upper()
                    if col_transp
                    else "NÃO INFORMADA"
                )
                df_temp["Valor_NF"] = (
                    pd.to_numeric(df_sheet[col_nf], errors="coerce").fillna(0.0)
                    if col_nf
                    else 0.0
                )
                df_temp["Aba_Origem"] = str(nome_aba).strip()

                df_temp = df_temp.dropna(subset=["DATA"])
                dfs_abas.append(df_temp)

        if not dfs_abas:
            return pd.DataFrame()

        df_frete_total = pd.concat(dfs_abas, ignore_index=True)
        df_frete_total["DATA"] = df_frete_total["DATA"].astype("datetime64[ns]")
        return df_frete_total.sort_values("DATA").reset_index(drop=True)

    except Exception as e:
        st.error(f"Erro ao ler abas (A-U) da planilha de frete: {e}")
        return pd.DataFrame()


@st.cache_data(ttl=60, show_spinner=False)
def load_resumo_terceiros_MNOP(_sig: str = "") -> pd.DataFrame:
    """Lê e consolida a última tabela de cada aba (Rótulos de Linha | Vlr. Nota Fiscal | VL. FRETE | %) dentro de A-U."""
    filepath = get_frete_filepath()
    if not filepath:
        return pd.DataFrame()

    try:
        buf = _read_file_buffer(filepath)
        if not buf:
            return pd.DataFrame()
        todas_abas = pd.read_excel(buf, sheet_name=None)
        dfs_resumo = []

        for nome_aba, df_raw in todas_abas.items():
            if df_raw is None or df_raw.empty:
                continue

            df_au = df_raw.iloc[:, :21].copy()
            cols_upper = [str(c).strip().upper() for c in df_au.columns]

            idx_rot = next((i for i, c in enumerate(cols_upper) if "RÓTULOS" in c or "ROTULOS" in c), None)

            if idx_rot is not None and idx_rot + 2 < df_au.shape[1]:
                col_nome = df_au.columns[idx_rot]
                col_nf_sum = df_au.columns[idx_rot + 1]
                col_fr_sum = df_au.columns[idx_rot + 2]

                df_sub = df_au[[col_nome, col_nf_sum, col_fr_sum]].dropna(subset=[col_nome]).copy()
                df_sub.columns = ["Transportadora", "Valor_NF", "Valor_Frete"]
                df_sub["Transportadora"] = df_sub["Transportadora"].astype(str).str.strip().str.upper()
                df_sub = df_sub[
                    ~df_sub["Transportadora"].str.contains("TOTAL")
                    & ~df_sub["Transportadora"].isin(["NAN", "NONE", ""])
                ]
                df_sub["Valor_NF"] = pd.to_numeric(df_sub["Valor_NF"], errors="coerce").fillna(0.0)
                df_sub["Valor_Frete"] = pd.to_numeric(df_sub["Valor_Frete"], errors="coerce").fillna(0.0)
                df_sub["Aba_Origem"] = str(nome_aba).strip()
                dfs_resumo.append(df_sub)

        if not dfs_resumo:
            return pd.DataFrame()

        df_consolidado = (
            pd.concat(dfs_resumo, ignore_index=True)
            .groupby("Transportadora", as_index=False)[["Valor_NF", "Valor_Frete"]]
            .sum()
        )
        df_consolidado["Pct_Frete"] = (
            df_consolidado["Valor_Frete"] / df_consolidado["Valor_NF"].replace(0, pd.NA)
        ).fillna(0.0)
        return df_consolidado.sort_values("Valor_Frete", ascending=False).reset_index(drop=True)

    except Exception as e:
        st.error(f"Erro ao consolidar resumo de transportadoras (A-U): {e}")
        return pd.DataFrame()


@st.cache_data(ttl=60, show_spinner=False)
def load_dados_sla(_sig: str = "") -> pd.DataFrame:
    """Lê a planilha SLA (.enc, .xls, .xlsx ou .csv) e aplica as regras oficiais de SLA."""
    filepath = get_sla_filepath()
    if not filepath:
        return pd.DataFrame()

    buf = _read_file_buffer(filepath)
    if not buf:
        return pd.DataFrame()

    df_raw = None
    try:
        df_raw = pd.read_excel(buf)
    except Exception:
        for enc in ["latin1", "utf-8", "cp1252"]:
            try:
                if isinstance(buf, io.BytesIO):
                    buf.seek(0)
                df_raw = pd.read_csv(buf, sep="\t", encoding=enc)
                break
            except Exception:
                continue

    if df_raw is None or df_raw.empty:
        return pd.DataFrame()

    df = df_raw.copy()
    df.columns = [str(c).strip() for c in df.columns]

    for col_txt in ["Cliente", "Transport."]:
        if col_txt in df.columns:
            df[col_txt] = (
                df[col_txt]
                .fillna("NÃO INFORMADO")
                .astype(str)
                .str.replace("Ã\x8d", "Í", regex=False)
                .str.replace("Ã\x83", "Ã", regex=False)
                .str.replace("Ã\x87", "Ç", regex=False)
                .str.strip()
                .str.upper()
            )

    df["Dt_Previsao"] = pd.to_datetime(df.get("Previsão de Entrega"), dayfirst=True, errors="coerce").dt.normalize()
    df["Dt_Romaneio"] = pd.to_datetime(df.get("Dt. Romaneio"), dayfirst=True, errors="coerce").dt.normalize()
    df["Dt_Entrega_Real"] = pd.to_datetime(df.get("Dt. Entrega Real"), dayfirst=True, errors="coerce").dt.normalize()

    df.loc[df["Dt_Previsao"].dt.year < 2020, "Dt_Previsao"] = pd.NaT

    if "NF" in df.columns:
        df["NF_Str"] = df["NF"].apply(
            lambda x: str(int(x)) if pd.notna(x) and str(x).replace(".", "").isdigit() else str(x).strip()
        )
    else:
        df["NF_Str"] = "-"

    return df


def load_treated_data_cached():
    """Carrega todas as bases unificadas invalidando o cache automaticamente se algum arquivo mudar."""
    sig = _get_files_signature()
    df_prod = load_dados_producao(sig)
    df_rom = load_dados_romaneios(sig)
    df_fat_clientes, df_fat_bruto = load_dados_faturamento(sig)
    df_frete = load_dados_frete(sig)
    return df_prod, df_rom, df_fat_clientes, df_fat_bruto, df_frete