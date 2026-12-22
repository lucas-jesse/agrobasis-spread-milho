import os
import json
import requests
import pandas as pd
import gspread
from io import StringIO
from datetime import datetime
from zoneinfo import ZoneInfo
from google.oauth2.service_account import Credentials

URL = "https://br.tradingview.com/symbols/BMFBOVESPA-CCM1!/contracts/"
NOME_PLANILHA = "Historico Spread Milho"

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36",
    "Accept-Language": "pt-BR,pt;q=0.9,en;q=0.8",
}

# Data do pregão no horário do Brasil. O cron do GitHub atrasa com frequência e
# às vezes roda depois da meia-noite: antes das 9h (B3 fechada) o ajuste lido
# ainda é o do pregão anterior, então a linha recebe a data do último dia útil.
from datetime import timedelta
agora = datetime.now(ZoneInfo("America/Sao_Paulo"))
pregao = agora.date()
if agora.hour < 9:
    pregao -= timedelta(days=1)
while pregao.weekday() >= 5:
    pregao -= timedelta(days=1)
data_hoje = pregao.strftime("%d/%m/%y")
data_calendario = agora.strftime("%d/%m/%y")

resposta = requests.get(URL, headers=headers, timeout=20)
resposta.raise_for_status()

tabelas = pd.read_html(StringIO(resposta.text))
df = tabelas[0].copy()

linha = {"Data": data_hoje}

for _, row in df.iterrows():
    simbolo = str(row["Símbolo"])

    codigo = simbolo[:4]
    ano = simbolo[4:8]
    coluna = f"{codigo}{ano[-2:]}"

    preco = float(row["Preço"]) / 100
    linha[coluna] = preco

print("Linha capturada:")
print(linha)

scope = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive"
]

if "GOOGLE_CREDENTIALS" in os.environ:
    credenciais = json.loads(os.environ["GOOGLE_CREDENTIALS"])
    creds = Credentials.from_service_account_info(credenciais, scopes=scope)
else:
    creds = Credentials.from_service_account_file("credenciais.json", scopes=scope)

client = gspread.authorize(creds)
planilha = client.open(NOME_PLANILHA)
aba = planilha.sheet1

cabecalho = aba.row_values(1)
datas_existentes = aba.col_values(1)

# Vencimentos novos (que entraram em negociação depois que a planilha foi criada)
# ganham coluna própria no fim do cabeçalho e o histórico diário preenchido
# a partir do TradingView. Sem isso, a curva ficava presa nos contratos antigos.
novas = [c for c in linha if c != "Data" and c not in cabecalho]
if novas:
    from gspread.utils import rowcol_to_a1
    if aba.col_count < len(cabecalho) + len(novas):
        aba.add_cols(len(cabecalho) + len(novas) - aba.col_count)
    for c in novas:
        cabecalho.append(c)
        col = len(cabecalho)
        valores = [c] + [""] * (len(datas_existentes) - 1)
        try:
            from tv_historico import historico
            sim = [s for s in df["Símbolo"].astype(str) if f"{s[:4]}{s[6:8]}" == c][0]
            serie = historico(f"BMFBOVESPA:{sim[:8]}", "D", 1500)
            serie.index = pd.to_datetime(serie.index).normalize()
            if serie.median() > 300:  # cotação em centavos
                serie = serie / 100
            por_data = {d.strftime("%d/%m/%y"): round(float(v), 2) for d, v in serie.items()}
            valores = [c] + [por_data.get(str(d).strip(), "") for d in datas_existentes[1:]]
            print(f"{c}: histórico do TradingView com {sum(v != '' for v in valores[1:])} pregões")
        except Exception as e:
            print(f"Aviso: sem histórico para {c} ({e}); a coluna começa vazia.")
        fim = rowcol_to_a1(len(valores), col)
        aba.update(range_name=f"{rowcol_to_a1(1, col)}:{fim}", values=[[v] for v in valores])
        print(f"Coluna {c} criada na planilha.")

nova_linha = [linha.get(coluna, "") for coluna in cabecalho]

# Procura a data do pregão na coluna A
numero_linha = None

# Corrige linha gravada com a data do calendário por uma execução de madrugada
if data_calendario != data_hoje and data_hoje not in [str(d).strip() for d in datas_existentes]:
    for i, data in enumerate(datas_existentes, start=1):
        if str(data).strip() == data_calendario:
            aba.update(range_name=f"A{i}", values=[[data_hoje]])
            datas_existentes[i - 1] = data_hoje
            print(f"Linha {data_calendario} renomeada para {data_hoje}.")
            break

for i, data in enumerate(datas_existentes, start=1):
    if str(data).strip() == data_hoje:
        numero_linha = i
        break

if numero_linha:
    aba.update(
        range_name=f"A{numero_linha}",
        values=[nova_linha]
    )
    print(f"Data {data_hoje} já existia. Linha atualizada.")
else:
    aba.append_row(nova_linha)
    print(f"Data {data_hoje} não existia. Nova linha gravada.")

# ──────────────────────────────────────────────────────────────────
# A partir daqui, o Sheets (que o dashboard depende) já está
# atualizado com sucesso. Só agora, depois disso, exporta também um
# JSON público e enxuto (só a curva do dia, sem histórico) pra ser
# consumido pelo Simulador de Spread de Milho via fetch() direto no
# navegador do visitante do site. O Google Sheets exige autenticação
# e não é servível publicamente como está; este arquivo é commitado
# no repositório pelo próprio workflow do GitHub Actions e servido
# via raw.githubusercontent.com (preferido a um CDN com cache
# agressivo, já que o dado muda todo dia).
# Fica dentro de um try/except de propósito: se essa parte falhar
# por qualquer motivo, o script termina com sucesso do mesmo jeito,
# porque a parte que o dashboard depende (Sheets) já rodou antes e
# está isolada desta.
# ──────────────────────────────────────────────────────────────────
try:
    data_atualizacao = datetime.now(ZoneInfo("America/Sao_Paulo")).strftime("%d/%m/%Y %H:%M")

    curva_publica = {
        "atualizado_em": data_atualizacao,
        "fonte": "TradingView (BMFBOVESPA-CCM1!)",
        "curva": {k: v for k, v in linha.items() if k != "Data"}
    }

    CAMINHO_JSON = "dados/curva_ccm.json"
    os.makedirs(os.path.dirname(CAMINHO_JSON), exist_ok=True)
    with open(CAMINHO_JSON, "w", encoding="utf-8") as f:
        json.dump(curva_publica, f, ensure_ascii=False, indent=2)

    print(f"JSON público gravado em {CAMINHO_JSON}: {curva_publica}")
except Exception as e:
    print(f"Aviso: não consegui gravar o JSON público da curva (não afeta o Sheets/dashboard). Erro: {e}")
