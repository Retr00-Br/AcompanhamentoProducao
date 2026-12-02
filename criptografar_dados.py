import os
import glob
from cryptography.fernet import Fernet


def obter_ou_gerar_chave() -> bytes:
    # 1. Tenta ler da variável de ambiente
    chave_env = os.environ.get("DATA_ENCRYPTION_KEY")
    if chave_env:
        return chave_env.strip().encode("utf-8")

    # 2. Tenta ler de .streamlit/secrets.toml local
    secrets_path = os.path.join(".streamlit", "secrets.toml")
    if os.path.exists(secrets_path):
        with open(secrets_path, "r", encoding="utf-8") as f:
            for linha in f:
                if "DATA_ENCRYPTION_KEY" in linha and "=" in linha:
                    val = linha.split("=", 1)[1].strip().strip('"').strip("'")
                    if val:
                        return val.encode("utf-8")

    # 3. Gera uma nova chave e salva em .streamlit/secrets.toml (ignorado pelo Git)
    nova_chave = Fernet.generate_key().decode("utf-8")
    os.makedirs(".streamlit", exist_ok=True)
    with open(secrets_path, "a", encoding="utf-8") as f:
        f.write(f'\nDATA_ENCRYPTION_KEY = "{nova_chave}"\n')

    print("=" * 70)
    print("🔑 NOVA CHAVE DE CRIPTOGRAFIA GERADA E SALVA EM .streamlit/secrets.toml")
    print("Copie a linha abaixo e cole nos Secrets do Streamlit Cloud:")
    print(f'DATA_ENCRYPTION_KEY = "{nova_chave}"')
    print("=" * 70)
    return nova_chave.encode("utf-8")


def criptografar_pasta_data():
    chave = obter_ou_gerar_chave()
    fernet = Fernet(chave)

    os.makedirs("data", exist_ok=True)
    arquivos_originais = []
    for ext in ("*.xlsx", "*.xls", "*.csv"):
        arquivos_originais.extend(glob.glob(os.path.join("data", ext)))

    arquivos_originais = [f for f in arquivos_originais if not os.path.basename(f).startswith("~$")]

    if not arquivos_originais:
        print("⚠️ Nenhuma planilha (.xlsx, .xls, .csv) encontrada em ./data/.")
        return

    # Remove arquivos .enc antigos que não têm mais correspondente original
    nomes_esperados_enc = {os.path.basename(f) + ".enc" for f in arquivos_originais}
    for enc_existente in glob.glob(os.path.join("data", "*.enc")):
        if os.path.basename(enc_existente) not in nomes_esperados_enc:
            os.remove(enc_existente)
            print(f"🗑️ Removido obsoleto: {enc_existente}")

    for caminho_orig in sorted(arquivos_originais):
        with open(caminho_orig, "rb") as f_in:
            dados_claros = f_in.read()

        dados_criptografados = fernet.encrypt(dados_claros)
        caminho_enc = caminho_orig + ".enc"

        with open(caminho_enc, "wb") as f_out:
            f_out.write(dados_criptografados)

        print(f"🔒 Criptografado com sucesso: {caminho_orig} -> {caminho_enc}")

    print("\n✅ Pronto! Agora você pode rodar 'git add .', 'git commit' e 'git push' com segurança.")


if __name__ == "__main__":
    criptografar_pasta_data()