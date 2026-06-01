import os
import cv2
import pytesseract
import pandas as pd
from datetime import datetime

# =====================================================
# CONFIGURAÇÕES DO TESSERACT (AJUSTE SE NECESSÁRIO)
# =====================================================

TESSERACT_CMD = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
TESSDATA_PATH = r"C:\Program Files\Tesseract-OCR\tessdata"

pytesseract.pytesseract.tesseract_cmd = TESSERACT_CMD
os.environ["TESSDATA_PREFIX"] = TESSDATA_PATH

# Teste imediato do Tesseract
try:
    print("Tesseract:", pytesseract.get_tesseract_version())
except Exception as e:
    raise RuntimeError(
        f"Erro ao acessar o Tesseract em '{TESSERACT_CMD}'. "
        f"Verifique se o caminho está correto.\nDetalhes: {e}"
    )

# =====================================================
# CONFIGURAÇÕES DO PROJETO
# =====================================================

PASTA_IMAGENS = "imagens"

PALAVRAS_CHAVE = [
    "SERIAL NUMBER", "S/N", "NUMERO DE SERIE",
    "SERVICE TAG", "IMEI", "MODELO", "PRN",
    "KL", "BR", "CN", "NOME"
]

IDIOMAS_OCR = "por+eng"

# Saída (fora do OneDrive para evitar lock)
PASTA_SAIDA = r"C:\ocr"
os.makedirs(PASTA_SAIDA, exist_ok=True)

timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
CAMINHO_EXCEL = os.path.join(PASTA_SAIDA, f"dados_{timestamp}.xlsx")

# =====================================================
# FUNÇÕES
# =====================================================

def preprocess_image(image):
    """Pré-processamento para melhorar OCR"""
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    gray = cv2.GaussianBlur(gray, (5, 5), 0)
    _, binary = cv2.threshold(
        gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU
    )
    return binary


def contem_palavra_chave(linha):
    for palavra in PALAVRAS_CHAVE:
        if palavra in linha.upper():
            return palavra
    return None


# =====================================================
# PROCESSAMENTO PRINCIPAL
# =====================================================

if not os.path.isdir(PASTA_IMAGENS):
    raise FileNotFoundError(
        f"Pasta de imagens não encontrada: '{PASTA_IMAGENS}'"
    )

dados = []

for nome_arquivo in os.listdir(PASTA_IMAGENS):
    if not nome_arquivo.lower().endswith(
        (".png", ".jpg", ".jpeg", ".tiff", ".bmp")
    ):
        continue

    caminho_imagem = os.path.join(PASTA_IMAGENS, nome_arquivo)
    print(f"\n🔍 Processando: {nome_arquivo}")

    try:
        image = cv2.imread(caminho_imagem)
        if image is None:
            raise ValueError("Imagem não pôde ser carregada")

        image_pp = preprocess_image(image)

        texto = pytesseract.image_to_string(
            image_pp, lang=IDIOMAS_OCR
        )

        linhas = texto.splitlines()

        dados_imagem = {
            "ARQUIVO": nome_arquivo,
            "DADOS_EXTRAIDOS": ""
        }

        palavras_extraidas = {}

        for i, linha in enumerate(linhas):
            linha = linha.strip()
            if not linha:
                continue

            palavra = contem_palavra_chave(linha)
            if palavra and palavra not in palavras_extraidas:
                linhas_adicionais = []

                for j in range(1, 4):
                    if i + j < len(linhas):
                        prox = linhas[i + j].strip()
                        if not contem_palavra_chave(prox):
                            linhas_adicionais.append(prox)
                        else:
                            break

                palavras_extraidas[palavra] = " ".join(
                    [linha] + linhas_adicionais
                )

        dados_imagem["DADOS_EXTRAIDOS"] = " | ".join(
            palavras_extraidas.values()
        )

        dados.append(dados_imagem)

        print("✔ OCR concluído")

    except Exception as e:
        print(f"❌ Erro em {nome_arquivo}: {e}")

# =====================================================
# SALVAR NO EXCEL
# =====================================================

df = pd.DataFrame(dados)

if df.empty:
    print("\n⚠️ Nenhum dado extraído.")
else:
    df.to_excel(CAMINHO_EXCEL, index=False)
    print(f"\n📁 Arquivo Excel salvo em:\n{CAMINHO_EXCEL}")

print("\n✅ Processamento finalizado.")
