"""Coleta e modela juros futuros (DI1) e Focus para o painel "Copom e Juros Futuros".

Grava dados/juros.json com:
  - curva: contratos DI1 da B3 (taxa % a.a.), por vencimento, com dias úteis
  - copom: Selic implícita após cada reunião do Copom (modelo abaixo), variação em pontos-base,
           probabilidades entre os dois cenários de 25 pb mais próximos e a mediana do Focus por reunião
  - comparacao: o mesmo caminho implícito calculado com a curva de ~1 semana e ~1 mês atrás
  - focus: medianas anuais (IPCA, Selic, Câmbio, PIB) com a série semanal recente, e IPCA 12 meses
  - selic_hist: pontos de mudança da meta Selic desde 2023
E mantém dados/juros_hist.json (uma curva por dia, até 400 dias) para as comparações.

Modelo (padrão de mercado, "flat-forward" com degraus nas reuniões):
  - CDI diário constante entre reuniões; cada decisão vale a partir do dia útil seguinte ao 2º dia da reunião;
  - para cada vencimento j:  du_j · ln(1 + DI_j) = Σ_k n_jk · ln(1 + CDI_k), com n_jk = dias úteis do vencimento
    sob o regime k (dias úteis de hoje, inclusive, ao vencimento, exclusive, calendário ANBIMA, base 252);
  - resolvido por mínimos quadrados ponderados pela liquidez, com uma penalidade leve na variação entre
    reuniões consecutivas para estabilizar o resultado;
  - Selic implícita = CDI implícito + (meta Selic − CDI atual).
O resultado é o que a curva precifica: inclui prêmio de risco, sobretudo nos vencimentos mais longos.

Fontes: B3 via scanner público do TradingView (atraso de 10 a 15 min); Banco Central (SGS e Olinda/Focus).
"""
import json
import math
import time
from datetime import date, datetime, timedelta
from pathlib import Path
from urllib.parse import quote
from zoneinfo import ZoneInfo

import numpy as np
import requests

TZ = ZoneInfo("America/Sao_Paulo")
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36",
      "Origin": "https://br.tradingview.com", "Referer": "https://br.tradingview.com/"}
LETRAS = "FGHJKMNQUVXZ"

# Reuniões ordinárias do Copom: (1º dia, 2º dia = decisão). Fonte: calendários oficiais do Banco Central.
COPOM = [
    ("2026-12-08", "2026-12-09"),
    ("2027-01-26", "2027-01-27"), ("2027-03-16", "2027-03-17"), ("2027-04-27", "2027-04-28"),
    ("2027-06-15", "2027-06-16"), ("2027-08-03", "2027-08-04"), ("2027-09-21", "2027-09-22"),
    ("2027-10-26", "2027-10-27"), ("2027-12-07", "2027-12-08"),
]


# ---------------------------------------------------------------- calendário ANBIMA (feriados nacionais)
def pascoa(a):
    """Domingo de Páscoa (algoritmo de Meeus/Jones/Butcher)."""
    b, c = divmod(a, 100)
    d = (19 * (a % 19) + b - b // 4 - (b - (b + 8) // 25 + 1) // 3 + 15) % 30
    e = (32 + 2 * (b % 4) + 2 * (c // 4) - d - c % 4) % 7
    f = d + e - 7 * ((a % 19 + 11 * d + 22 * e) // 451) + 114
    return date(a, f // 31, f % 31 + 1)


_FER = {}


def feriados(a):
    if a not in _FER:
        p = pascoa(a)
        fixos = [(1, 1), (4, 21), (5, 1), (9, 7), (10, 12), (11, 2), (11, 15), (12, 25)]
        if a >= 2024:
            fixos.append((11, 20))  # Consciência Negra, feriado nacional desde 2024
        _FER[a] = {date(a, m, d) for m, d in fixos} | {p - timedelta(days=48), p - timedelta(days=47),
                                                        p - timedelta(days=2), p + timedelta(days=60)}
    return _FER[a]


def util(d):
    return d.weekday() < 5 and d not in feriados(d.year)


def dias_uteis(ini, fim):
    """Lista de dias úteis em [ini, fim)."""
    out, d = [], ini
    while d < fim:
        if util(d):
            out.append(d)
        d += timedelta(days=1)
    return out


def prox_util(d):
    d += timedelta(days=1)
    while not util(d):
        d += timedelta(days=1)
    return d


def primeiro_util(a, m):
    d = date(a, m, 1)
    while not util(d):
        d += timedelta(days=1)
    return d


# ---------------------------------------------------------------- coleta
def scanner(tickers, colunas):
    for endpoint in ("brazil", "futures", "global"):
        try:
            dados = []
            for i in range(0, len(tickers), 40):
                r = requests.post(f"https://scanner.tradingview.com/{endpoint}/scan",
                                  json={"symbols": {"tickers": tickers[i:i + 40], "query": {"types": []}}, "columns": colunas},
                                  headers=UA, timeout=25)
                r.raise_for_status()
                dados.extend(r.json().get("data", []) or [])
            if dados:
                return {x["s"]: dict(zip(colunas, x["d"])) for x in dados}
        except Exception as e:  # noqa: BLE001
            print("scanner", endpoint, e)
    return {}


def coletar_di1(hoje):
    meses, a, m = [], hoje.year, hoje.month
    for i in range(26):  # mensais no 1º ano; depois só jan, abr, jul e out (os líquidos)
        if i < 14 or m in (1, 4, 7, 10):
            meses.append((a, m))
        m += 1
        if m > 12:
            m, a = 1, a + 1
    meses += [(y, 1) for y in range(hoje.year + 2, hoje.year + 11) if (y, 1) not in meses]
    tick = {f"BMFBOVESPA:DI1{LETRAS[mm - 1]}{aa}": (aa, mm) for aa, mm in meses}
    res = scanner(list(tick), ["close", "volume", "open_interest", "change"])
    out = []
    for t, (aa, mm) in tick.items():
        v = res.get(t)
        if not v or v.get("close") is None:
            continue
        taxa = float(v["close"])
        venc = primeiro_util(aa, mm)
        if not 1 <= taxa <= 40 or venc <= hoje:
            continue
        out.append({"contrato": f"DI1{LETRAS[mm - 1]}{str(aa)[-2:]}", "vencimento": venc.isoformat(), "taxa": round(taxa, 3),
                    "volume": v.get("volume"), "em_aberto": v.get("open_interest"),
                    "var_bp": round((taxa - taxa / (1 + v["change"] / 100)) * 100, 1) if v.get("change") is not None else None})
    out.sort(key=lambda x: x["vencimento"])
    # contratos sem liquidez às vezes trazem ajuste defasado: descarta o ponto que foge dos vizinhos
    limpo = []
    for i, x in enumerate(out):
        if 0 < i < len(out) - 1 and (x.get("em_aberto") or 0) < 50000:
            a, b = out[i - 1], out[i + 1]
            ta, tb, tx = (date.fromisoformat(y["vencimento"]).toordinal() for y in (a, b, x))
            meio = a["taxa"] + (b["taxa"] - a["taxa"]) * (tx - ta) / (tb - ta)
            if abs(x["taxa"] - meio) > 0.06:
                print("descartado", x["contrato"], x["taxa"], round(meio, 3))
                continue
        limpo.append(x)
    return limpo


def sgs(serie, ini, fim):
    r = requests.get(f"https://api.bcb.gov.br/dados/serie/bcdata.sgs.{serie}/dados",
                     params={"formato": "json", "dataInicial": ini.strftime("%d/%m/%Y"), "dataFinal": fim.strftime("%d/%m/%Y")},
                     headers={"User-Agent": UA["User-Agent"]}, timeout=40)
    r.raise_for_status()
    return [(datetime.strptime(x["data"], "%d/%m/%Y").date(), float(x["valor"])) for x in r.json()]


def olinda(recurso, filtro, top=5000, orderby="Data desc"):
    q = {"$top": str(top), "$filter": filtro, "$orderby": orderby, "$format": "json"}
    url = (f"https://olinda.bcb.gov.br/olinda/servico/Expectativas/versao/v1/odata/{recurso}?"
           + "&".join(f"{k}={quote(v, safe='')}" for k, v in q.items()))
    r = requests.get(url, headers={"User-Agent": UA["User-Agent"]}, timeout=60)
    r.raise_for_status()
    return r.json()["value"]


def coletar_focus(hoje):
    ini = (hoje - timedelta(days=120)).isoformat()
    anos = [hoje.year, hoje.year + 1, hoje.year + 2]
    inds = ["IPCA", "Selic", "Câmbio", "PIB Total"]
    filtro = ("(" + " or ".join(f"Indicador eq '{i}'" for i in inds) + f") and Data ge '{ini}' and baseCalculo eq 0 and ("
              + " or ".join(f"DataReferencia eq '{a}'" for a in anos) + ")")
    v = olinda("ExpectativasMercadoAnuais", filtro)
    # uma observação por semana (a última data de cada semana, como no boletim de segunda-feira)
    ser = {}
    for x in v:
        d = date.fromisoformat(x["Data"])
        sem = d - timedelta(days=d.weekday())
        k = (x["Indicador"], str(x["DataReferencia"]))
        atual = ser.setdefault(k, {}).get(sem)
        if atual is None or d > atual[0]:
            ser[k][sem] = (d, x["Mediana"])
    anuais = {}
    for (ind, ano), sem in ser.items():
        pts = sorted(sem.values())[-16:]
        anuais.setdefault(ind, {})[ano] = {"datas": [p[0].isoformat() for p in pts], "mediana": [round(p[1], 3) for p in pts]}
    data_ult = max((date.fromisoformat(x["Data"]) for x in v), default=None)

    # Selic por reunião do Copom
    vs = olinda("ExpectativasMercadoSelic", f"Data ge '{(hoje - timedelta(days=60)).isoformat()}' and baseCalculo eq 0")
    reun = {}
    if vs:
        ult = max(x["Data"] for x in vs)
        for x in vs:
            if x["Data"] == ult:
                reun[x["Reuniao"]] = round(x["Mediana"], 3)
        # mesma coleta de ~4 semanas antes, para mostrar como os economistas mudaram de ideia
        alvo = (date.fromisoformat(ult) - timedelta(days=28)).isoformat()
        datas_ant = sorted({x["Data"] for x in vs if x["Data"] <= alvo})
        reun_ant = {x["Reuniao"]: round(x["Mediana"], 3) for x in vs if datas_ant and x["Data"] == datas_ant[-1]}
    else:
        ult, reun_ant, datas_ant = None, {}, []

    # IPCA esperado para os próximos 12 meses (suavizado)
    try:
        v12 = olinda("ExpectativasMercadoInflacao12Meses", "Indicador eq 'IPCA' and Suavizada eq 'S' and baseCalculo eq 0", top=40)
        ipca12 = {"data": v12[0]["Data"], "mediana": round(v12[0]["Mediana"], 2)} if v12 else None
    except Exception as e:  # noqa: BLE001
        print("ipca12", e)
        ipca12 = None
    return {"data": data_ult.isoformat() if data_ult else None, "anuais": anuais,
            "selic_reuniao": {"data": ult, "mediana": reun, "data_anterior": datas_ant[-1] if datas_ant else None, "anterior": reun_ant},
            "ipca_12m": ipca12}


# ---------------------------------------------------------------- modelo
def reunioes_efetivas(ref):
    """Reuniões cuja decisão ainda não passou na data de referência, com o 1º dia útil de vigência."""
    out = []
    for i, (d1, d2) in enumerate(COPOM):
        dec = date.fromisoformat(d2)
        if dec >= ref:
            out.append({"id": i, "inicio": d1, "decisao": d2, "vigencia": prox_util(dec)})
    return out


def implicito(ref, curva, cdi0, lam=25.0):
    """Caminho do CDI implícito por reunião. curva: lista de (vencimento: date, taxa %, peso)."""
    reun = reunioes_efetivas(ref)
    if not reun:
        return None
    ult_vig = reun[-1]["vigencia"]
    # vértices: do 1º após ~5 dias úteis até o primeiro vencimento depois da última reunião modelada
    vert, passou = [], False
    for venc, taxa, peso in sorted(curva):
        if len(dias_uteis(ref, venc)) < 5:
            continue
        if passou:
            break
        vert.append((venc, taxa, peso))
        if venc > ult_vig:
            passou = True
    reun = [r for r in reun if r["vigencia"] < vert[-1][0]]
    K = len(reun)
    if K == 0 or len(vert) < 2:
        return None
    x0 = math.log(1 + cdi0 / 100)
    A, b, w = [], [], []
    for venc, taxa, peso in vert:
        dias = dias_uteis(ref, venc)
        n = [0] * (K + 1)
        for d in dias:
            k = sum(1 for r in reun if r["vigencia"] <= d)
            n[k] += 1
        A.append(n[1:])
        b.append(len(dias) * math.log(1 + taxa / 100) - n[0] * x0)
        w.append(peso)
    # penalidade leve na variação entre reuniões consecutivas (em "dias" equivalentes)
    for k in range(K):
        lin = [0.0] * K
        lin[k] = lam
        if k:
            lin[k - 1] = -lam
        A.append(lin)
        b.append(lam * x0 if k == 0 else 0.0)
        w.append(0.35)
    A, b, w = np.array(A, float), np.array(b, float), np.sqrt(np.array(w, float))
    x, *_ = np.linalg.lstsq(A * w[:, None], b * w, rcond=None)
    cdi = [(math.exp(v) - 1) * 100 for v in x]
    # erro de ajuste em pontos-base por vértice
    erros = []
    for i, (venc, taxa, _) in enumerate(vert):
        dias = len(dias_uteis(ref, venc))
        lado = A[i] @ x + (dias - A[i].sum()) * x0
        erros.append(round(((math.exp(lado / dias) - 1) * 100 - taxa) * 100, 1))
    return {"reunioes": reun, "cdi": cdi, "vertices": [v[0].isoformat() for v in vert], "erro_bp": erros}


def probabilidades(delta_bp):
    """Divide a variação implícita entre os dois cenários de 25 pb mais próximos."""
    lo = math.floor(delta_bp / 25) * 25
    hi = lo + 25
    p_hi = (delta_bp - lo) / 25
    cen = [(lo, 1 - p_hi), (hi, p_hi)]
    cen = [(int(c), round(p * 100)) for c, p in cen if p >= 0.005]
    return sorted(cen, key=lambda c: -c[1])


def pesos(di):
    oi = [max(1, x.get("em_aberto") or 1) for x in di]
    mx = max(oi)
    return [max(0.25, math.sqrt(o / mx)) for o in oi]


def caminho(ref, di_lista, cdi0, selic0, focus_reun=None):
    curva = [(date.fromisoformat(x["vencimento"]), x["taxa"], p) for x, p in zip(di_lista, pesos(di_lista))]
    m = implicito(ref, curva, cdi0)
    if not m:
        return None
    spread = selic0 - cdi0
    out, ant = [], selic0
    contagem = {}
    for r, c in zip(m["reunioes"], m["cdi"]):
        selic = c + spread
        ano = r["decisao"][:4]
        contagem[ano] = contagem.get(ano, 0) + 1
        rot = f"R{contagem[ano]}/{ano}"
        # o Focus numera as reuniões do ano (R1 a R8); a de dez/2026 é a R8/2026
        if ano == "2026":
            rot = "R8/2026"
        delta = (selic - ant) * 100
        item = {"reuniao": rot, "decisao": r["decisao"], "vigencia": r["vigencia"].isoformat(),
                "selic": round(selic, 3), "delta_bp": round(delta, 1), "acum_bp": round((selic - selic0) * 100, 1),
                "cenarios": probabilidades(delta)}
        if focus_reun and rot in focus_reun:
            item["focus"] = focus_reun[rot]
        out.append(item)
        ant = selic
    return {"ref": ref.isoformat(), "cdi": round(cdi0, 3), "selic": selic0, "reunioes": out,
            "vertices": m["vertices"], "erro_bp": m["erro_bp"]}


def fwd_medio(di_lista, de, ate, ref):
    """CDI médio implícito entre dois vencimentos (taxa a termo)."""
    v = {x["vencimento"]: x["taxa"] for x in di_lista}
    if de not in v or ate not in v:
        return None
    d1 = len(dias_uteis(ref, date.fromisoformat(de)))
    d2 = len(dias_uteis(ref, date.fromisoformat(ate)))
    f = ((1 + v[ate] / 100) ** (d2 / 252) / (1 + v[de] / 100) ** (d1 / 252)) ** (252 / (d2 - d1)) - 1
    return round(f * 100, 3)


# ---------------------------------------------------------------- execução
def tentar(nome, fn, *a):
    for i in range(3):
        try:
            return fn(*a)
        except Exception as e:  # noqa: BLE001
            print(f"falha {nome} ({i + 1}/3): {type(e).__name__}: {e}"[:300])
            time.sleep(3 + 4 * i)
    return None


def main():
    agora = datetime.now(TZ)
    hoje = agora.date()
    arq, hist_p = Path("dados/juros.json"), Path("dados/juros_hist.json")
    antigo = json.loads(arq.read_text(encoding="utf-8")) if arq.exists() else {}

    di = tentar("di1", coletar_di1, hoje) or antigo.get("curva")
    if not di:
        raise SystemExit("sem curva de DI")
    focus = tentar("focus", coletar_focus, hoje) or antigo.get("focus")
    cdi_s = tentar("cdi", sgs, 4389, hoje - timedelta(days=60), hoje) or []
    selic_s = tentar("selic", sgs, 432, date(2023, 1, 1), hoje) or []
    if not cdi_s or not selic_s:
        raise SystemExit("sem CDI ou Selic do Banco Central")
    cdi_d = dict(cdi_s)
    selic0 = selic_s[-1][1]
    cdi0 = cdi_s[-1][1]

    # histórico de curvas (semeado com o da Curva do Dólar, que já guarda o DI1 por dia)
    hist = json.loads(hist_p.read_text(encoding="utf-8")) if hist_p.exists() else {}
    if not hist and Path("dados/cambio_curvas.json").exists():
        for d, c in json.loads(Path("dados/cambio_curvas.json").read_text(encoding="utf-8")).items():
            if c.get("di1"):
                hist[d] = {"di1": c["di1"]}
    hist[hoje.isoformat()] = {"di1": {x["contrato"]: x["taxa"] for x in di}}
    hist = dict(sorted(hist.items())[-400:])

    def selic_em(d):
        v = selic0
        for dd, s in selic_s:
            if dd <= d:
                v = s
        return v

    def cdi_em(d):
        cand = [k for k in cdi_d if k <= d]
        return cdi_d[max(cand)] if cand else cdi0

    def lista_hist(d):
        out = []
        for c, t in hist[d]["di1"].items():
            le, yy = c[3], 2000 + int(c[4:6])
            out.append({"contrato": c, "vencimento": primeiro_util(yy, LETRAS.index(le) + 1).isoformat(), "taxa": t, "em_aberto": None})
        return [x for x in sorted(out, key=lambda x: x["vencimento"]) if x["vencimento"] > d]

    freun = (focus or {}).get("selic_reuniao", {}).get("mediana") or {}
    atual = caminho(hoje, di, cdi0, selic0, freun)
    comp = {}
    for nome, dias in (("semana", 7), ("mes", 30)):
        alvo = (hoje - timedelta(days=dias)).isoformat()
        cands = [d for d in hist if d <= alvo and d >= (hoje - timedelta(days=dias + 10)).isoformat() and util(date.fromisoformat(d))]
        if cands:
            d = max(cands)
            dd = date.fromisoformat(d)
            c = caminho(dd, lista_hist(d), cdi_em(dd), selic_em(dd))
            if c:
                comp[nome] = {"data": d, "reunioes": {r["decisao"]: r["selic"] for r in c["reunioes"]},
                              "curva": hist[d]["di1"]}

    # série diária da Selic implícita para o fim do horizonte e para a próxima reunião (evolução)
    evol = []
    for d in sorted(hist)[-120:]:
        dd = date.fromisoformat(d)
        if not util(dd):
            continue
        try:
            c = caminho(dd, lista_hist(d), cdi_em(dd), selic_em(dd))
        except Exception:  # noqa: BLE001
            c = None
        if c and c["reunioes"]:
            evol.append({"data": d, "fim": c["reunioes"][-1]["selic"], "fim_decisao": c["reunioes"][-1]["decisao"]})

    # pontos de mudança da meta Selic
    mud, ult = [], None
    for d, s in selic_s:
        if s != ult:
            mud.append([d.isoformat(), s])
            ult = s

    venc = [x["vencimento"] for x in di]
    jan = [v for v in venc if v[5:7] == "01"]
    fwd = {}
    for a, b2 in zip(jan, jan[1:]):
        f = fwd_medio(di, a, b2, hoje)
        if f:
            fwd[a[:4]] = f  # CDI médio implícito no ano civil que começa nesse vencimento

    for x in di:
        x["du"] = len(dias_uteis(hoje, date.fromisoformat(x["vencimento"])))

    novo = {
        "atualizado_em": agora.strftime("%d/%m/%Y %H:%M"),
        "fonte": "B3 via TradingView (atraso de 10 a 15 min) · Banco Central (Selic, CDI, Focus)",
        "selic": {"meta": selic0, "desde": mud[-1][0], "cdi": cdi0, "cdi_data": cdi_s[-1][0].isoformat()},
        "curva": di,
        "copom": atual,
        "comparacao": comp,
        "cdi_ano": fwd,
        "evolucao": evol,
        "focus": focus,
        "selic_hist": mud,
        "calendario": [{"inicio": a, "decisao": b} for a, b in COPOM],
    }
    arq.write_text(json.dumps(novo, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    hist_p.write_text(json.dumps(hist, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(json.dumps({"selic": novo["selic"], "copom": atual, "cdi_ano": fwd,
                      "comp": {k: v["reunioes"] for k, v in comp.items()},
                      "focus_reun": freun, "focus_data": (focus or {}).get("data")}, ensure_ascii=False, indent=1)[:6000])


if __name__ == "__main__":
    main()
