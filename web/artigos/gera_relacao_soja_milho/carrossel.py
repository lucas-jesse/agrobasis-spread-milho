"""Carrossel Instagram (1080x1350) do estudo da relação soja/milho, 21/12/2026.

Identidade dos carrosséis AgroBasis: fundo branco, logo, contador, assinatura com credenciais.
Uma ideia por página, número grande em destaque. Renderiza em 2x e reduz.
Dados: os mesmos do artigo /analises/relacao-soja-milho-estudo-safra-2027/ (CBOT 18/12/2026, USDA PSD dez/2026,
farmdoc 8/12/2026, praças AgroBasis de 10/12/2026).
"""
import json
from pathlib import Path
import pandas as pd
from PIL import Image, ImageDraw, ImageFont

S = 2
W, H = 1080 * S, 1350 * S
M = 84 * S
VERDE, VERDE2, VCLARO, MARROM, TEXTO, TEXTO2, LINHA, FAIXA = "#1E4812", "#54931B", "#A9C79A", "#A17149", "#222222", "#6B716D", "#E3E7E4", "#F4F7F2"
A = Path("/home/claude/agrobasis-spread-milho/fechamento/assets")
OUT = Path("/home/claude/agrobasis-spread-milho/web/artigos/img/instagram-relacao-soja-milho"); OUT.mkdir(parents=True, exist_ok=True)
ASSINATURA = "Lucas Jesse  ·  CNPI-P | CFP | Ancord Agro 100"
FONTE_PADRAO = "Fonte: CME Group (CBOT), fechamento de 18/12/2026 · Elaboração: AgroBasis"

sora = lambda t, w=700: ImageFont.truetype(str(A / f"sora-{w}.ttf"), int(t * S))
geist = lambda t, w=400: ImageFont.truetype(str(A / f"geist-sans-{w}.ttf"), int(t * S))
br = lambda v, c=2: f"{v:,.{c}f}".replace(",", "X").replace(".", ",").replace("X", ".")

lg = Image.open(A / "logo.png").convert("RGBA")
lg = lg.crop(lg.split()[3].point(lambda v: 255 if v > 24 else 0).getbbox())
LOGO = lg.resize((round(lg.width * 58 * S / lg.height), 58 * S), Image.LANCZOS)
TOTAL = 9
paginas = []


def base(fonte=FONTE_PADRAO, capa=False):
    n = len(paginas) + 1
    im = Image.new("RGB", (W, H), "#FFFFFF"); d = ImageDraw.Draw(im)
    if capa:
        d.rectangle([0, 0, W, 14 * S], fill=VERDE2)
    y = 74 * S
    im.paste(LOGO, (M, y), LOGO); d = ImageDraw.Draw(im)
    c = f"{n} / {TOTAL}"; fc = geist(24, 500)
    d.text((W - M - d.textlength(c, font=fc), y + 16 * S), c, font=fc, fill=TEXTO2)
    yr = H - 140 * S
    d.line([M, yr, W - M, yr], fill=LINHA, width=2 * S)
    d.text((M, yr + 24 * S), ASSINATURA, font=geist(24, 500), fill=TEXTO)
    d.text((M, yr + 62 * S), fonte, font=geist(18, 400), fill=TEXTO2)
    return im, d


def salvar(im):
    paginas.append(im.resize((W // S, H // S), Image.LANCZOS))


def quebrar(d, texto, fonte, larg):
    linhas, atual = [], ""
    for p in texto.split():
        t = (atual + " " + p).strip()
        if d.textlength(t, font=fonte) <= larg:
            atual = t
        else:
            linhas.append(atual); atual = p
    return linhas + [atual]


def texto(d, x, y, t, fonte, cor=TEXTO, larg=None, entre=1.32):
    larg = larg or (W - 2 * M)
    alt = fonte.size * entre
    for ln in quebrar(d, t, fonte, larg):
        d.text((x, y), ln, font=fonte, fill=cor); y += alt
    return y


def rich(d, x, y, partes, tam, larg=None, entre=1.36):
    """partes: lista de (texto, negrito?, cor); quebra por palavra"""
    larg = larg or (W - 2 * M)
    pal = []
    for t, b, c in partes:
        for i, p in enumerate(t.split(" ")):
            if p:
                pal.append((p, b, c))
    cx = x
    for p, b, c in pal:
        f = geist(tam, 600 if b else 400)
        w = d.textlength(p + " ", font=f)
        if cx + d.textlength(p, font=f) > x + larg:
            cx = x; y += tam * S * entre
        d.text((cx, y), p, font=f, fill=c); cx += w
    return y + tam * S * entre


def rotulo(d, y, t, cor=VERDE2):
    d.text((M, y), t.upper(), font=sora(22, 600), fill=cor)
    return y + 44 * S


def titulo(d, y, t, tam=54, cor=VERDE):
    return texto(d, M, y, t, sora(tam, 700), cor, entre=1.18)


def seta(d, y):
    fa = geist(26, 500); r = 30 * S
    cx, cy = W - M - r, y
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=VERDE)
    for a, b in [((cx - 13 * S, cy), (cx + 11 * S, cy)), ((cx + 2 * S, cy - 10 * S), (cx + 12 * S, cy)), ((cx + 2 * S, cy + 10 * S), (cx + 12 * S, cy))]:
        d.line([a, b], fill="#FFFFFF", width=4 * S)
    t = "Arraste para o lado"
    d.text((cx - r - 20 * S - d.textlength(t, font=fa), cy - 16 * S), t, font=fa, fill=TEXTO)


def cartao(d, x0, y0, x1, y1, cor=FAIXA, borda=None):
    d.rounded_rectangle([x0, y0, x1, y1], 26 * S, fill=cor, outline=borda, width=2 * S if borda else 0)


# ---------------------------------------------------------------- dados
D = json.load(open("/home/claude/agrobasis-spread-milho/dados/interculturas.json"))
SR = pd.DataFrame({k: D["serie"][k] for k in ["zs", "zc"]}, index=pd.to_datetime(D["serie"]["datas"]))
SR["sm"] = SR.zs / SR.zc
ANUAL = SR.sm.groupby(SR.index.year).mean()

# ---------------------------------------------------------------- 1 capa
im, d = base(capa=True)
y = 210 * S
y = rotulo(d, y, "Estudo · soja e milho em Chicago")
y = titulo(d, y, "A soja nunca valeu tanto frente ao milho desde 2023", 64)
y += 40 * S
big = sora(250, 700)
d.text((M - 8 * S, y - 30 * S), "2,88", font=big, fill=TEXTO)
wb = d.textlength("2,88", font=big)
d.text((M + wb + 24 * S, y + 70 * S), "×", font=sora(90, 700), fill=VERDE2)
y += 300 * S
y = rich(d, M, y, [("1 bushel de soja vale ", False, TEXTO), ("2,88 bushels de milho", True, VERDE),
                   (" na bolsa de Chicago. Em 15 anos, a relação ficou acima disso só ", False, TEXTO), ("9% do tempo.", True, VERDE)], 34)
y += 30 * S
cartao(d, M, y, W - M, y + 120 * S, "#FDF8F4", "#ECDCCB")
texto(d, M + 34 * S, y + 22 * S, "O que isso diz sobre o preço e a área de soja e milho em 2027?", geist(31, 600), "#5B4636", W - 2 * M - 68 * S, 1.28)
seta(d, H - 230 * S)
salvar(im)

# ---------------------------------------------------------------- 2 conceito e régua
im, d = base()
y = 200 * S
y = rotulo(d, y, "Como ler")
y = titulo(d, y, "Relação soja/milho: quantas vezes a soja vale o milho")
y += 26 * S
cartao(d, M, y, W - M, y + 110 * S, "#EEF4E7")
f = sora(40, 700); t = "preço da soja ÷ preço do milho"
d.text(((W - d.textlength(t, font=f)) / 2, y + 30 * S), t, font=f, fill=VERDE)
y += 160 * S
# régua 1,8 a 3,2
x0, x1 = M + 10 * S, W - M - 10 * S; vmin, vmax = 1.8, 3.2
px = lambda v: x0 + (v - vmin) / (vmax - vmin) * (x1 - x0)
yb = y + 170 * S; hb = 56 * S
for a, b, cor, nome in [(1.8, 2.2, "#E9D9C8", "milho\nfavorecido"), (2.2, 2.5, "#E6EEE1", "equilíbrio"), (2.5, 3.2, "#C9DDB9", "soja favorecida")]:
    d.rectangle([px(a), yb, px(b), yb + hb], fill=cor)
    for i, ln in enumerate(nome.split("\n")):
        fn = geist(23, 600)
        d.text(((px(a) + px(b)) / 2 - d.textlength(ln, font=fn) / 2, yb + hb + 18 * S + i * 30 * S), ln, font=fn, fill=TEXTO2)
for v in [2.2, 2.5]:
    fn = geist(22, 500); s = br(v, 1)
    d.text((px(v) - d.textlength(s, font=fn) / 2, yb - 34 * S), s, font=fn, fill=TEXTO2)
for v, cor, nome, alto in [(2.88, VERDE, "hoje: 2,88", True), (2.56, MARROM, "safra nova 2027: 2,56", False)]:
    x = px(v)
    yt = yb - (118 if alto else 70) * S
    d.line([x, yt + 40 * S, x, yb + hb], fill=cor, width=5 * S)
    d.ellipse([x - 10 * S, yb + hb / 2 - 10 * S, x + 10 * S, yb + hb / 2 + 10 * S], fill=cor)
    fn = sora(28, 700); tw = d.textlength(nome, font=fn)
    tx = min(x - tw / 2, W - M - tw)
    d.text((tx, yt), nome, font=fn, fill=cor)
y = yb + hb + 150 * S
for b, t in [("Primeiro vencimento:", " mostra qual grão está relativamente caro agora, com os estoques de hoje."),
             ("Safra nova (soja nov. ÷ milho dez.):", " é a que o produtor americano olha para decidir o que plantar.")]:
    d.ellipse([M, y + 14 * S, M + 14 * S, y + 28 * S], fill=VERDE2)
    y = rich(d, M + 34 * S, y, [(b, True, TEXTO), (t, False, TEXTO)], 31, W - 2 * M - 34 * S) + 18 * S
salvar(im)

# ---------------------------------------------------------------- 3 história 15 anos
im, d = base()
y = 200 * S
y = rotulo(d, y, "15 anos de dados")
y = titulo(d, y, "A relação de hoje está entre as mais altas em 15 anos")
y += 20 * S
y = texto(d, M, y, "Média de cada ano da relação no primeiro vencimento da CBOT", geist(28), TEXTO2)
gx0, gx1, gy0, gy1 = M + 50 * S, W - M, y + 50 * S, y + 600 * S
vmin, vmax = 1.8, 3.0
py = lambda v: gy1 - (v - vmin) / (vmax - vmin) * (gy1 - gy0)
d.rectangle([gx0, py(2.5), gx1, py(2.2)], fill=FAIXA)
for v in [1.8, 2.2, 2.5, 2.8]:
    d.line([gx0, py(v), gx1, py(v)], fill=LINHA, width=2)
    s = br(v, 1); fn = geist(20)
    d.text((gx0 - 12 * S - d.textlength(s, font=fn), py(v) - 12 * S), s, font=fn, fill=TEXTO2)
n = len(ANUAL); slot = (gx1 - gx0) / n; bw = slot * 0.66
for i, (ano, v) in enumerate(ANUAL.items()):
    x = gx0 + i * slot + (slot - bw) / 2
    cor = VERDE if ano == 2026 else (VERDE2 if v >= 2.6 else VCLARO)
    d.rounded_rectangle([x, py(v), x + bw, gy1], 5 * S, fill=cor)
    fn = geist(17, 600); s = br(v, 2)
    d.text((x + bw / 2 - d.textlength(s, font=fn) / 2, py(v) - 28 * S), s, font=fn, fill=TEXTO)
    fa = geist(18, 500 if ano == 2026 else 400); s = str(ano)[2:]
    d.text((x + bw / 2 - d.textlength(s, font=fa) / 2, gy1 + 12 * S), s, font=fa, fill=TEXTO if ano == 2026 else TEXTO2)
y = gy1 + 70 * S
y = rich(d, M, y, [("Hoje, no dia a dia: ", False, TEXTO), ("2,88.", True, VERDE), (" Picos anteriores: 3,28 em 2014 (estoque de soja dos EUA no mínimo de décadas) e 2,99 em 2023.", False, TEXTO)], 30)
salvar(im)

# ---------------------------------------------------------------- 4 por que subiu
im, d = base()
y = 200 * S
y = rotulo(d, y, "Por que a relação disparou")
y = titulo(d, y, "Não foi o milho que caiu. Foi a soja que andou sozinha")
y += 36 * S
cw = (W - 2 * M - 30 * S) / 2
for i, (nome, v, de, cor) in enumerate([("Soja em Chicago", "+19,5%", "US$ 10,62 → 12,69", VERDE), ("Milho em Chicago", "−0,7%", "US$ 4,45 → 4,41", MARROM)]):
    x = M + i * (cw + 30 * S)
    cartao(d, x, y, x + cw, y + 250 * S)
    d.text((x + 34 * S, y + 30 * S), nome, font=geist(27, 500), fill=TEXTO2)
    d.text((x + 30 * S, y + 72 * S), v, font=sora(84, 700), fill=cor)
    d.text((x + 34 * S, y + 190 * S), de, font=geist(25, 500), fill=TEXTO)
y += 280 * S
d.text((M, y), "1º vencimento, 18/12/2025 → 18/12/2026", font=geist(21), fill=TEXTO2)
y += 64 * S
for cor, b, t in [(VERDE, "China voltou cedo aos EUA:", " 19,8 milhões de t de soja americana compradas até 3/12, contra 4 milhões um ano antes."),
                  (VERDE, "Estoque americano curto:", " safra recorde de soja e, ainda assim, estoque final de só 6,5% do uso."),
                  (MARROM, "Milho com oferta grande:", " USDA cortou a exportação dos EUA, Brasil e Argentina com safras cheias e fundos vendidos em 186 mil contratos.")]:
    d.rounded_rectangle([M, y + 6 * S, M + 10 * S, y + 80 * S], 4 * S, fill=cor)
    y = rich(d, M + 34 * S, y, [(b, True, TEXTO), (t, False, TEXTO)], 30, W - 2 * M - 34 * S) + 26 * S
salvar(im)

# ---------------------------------------------------------------- 5 estoques
im, d = base("Fonte: USDA PSD, WASDE de dezembro/2026 · Elaboração: AgroBasis")
y = 200 * S
y = rotulo(d, y, "O que dizem os estoques")
y = titulo(d, y, "Nos EUA, a soja está mais apertada. No mundo, é o milho")
y += 34 * S
y = texto(d, M, y, "Estoque final sobre consumo, safra 2026/27", geist(28), TEXTO2) + 20 * S
cw = (W - 2 * M - 30 * S) / 2
for i, (nome, s_, m_) in enumerate([("Estados Unidos", 6.5, 11.5), ("Mundo", 28.0, 21.6)]):
    x = M + i * (cw + 30 * S)
    cartao(d, x, y, x + cw, y + 430 * S)
    d.text((x + 34 * S, y + 28 * S), nome, font=sora(32, 700), fill=TEXTO)
    vmax = 32
    by1 = y + 370 * S; altm = 240 * S
    for j, (lab, v, cor) in enumerate([("Soja", s_, VERDE), ("Milho", m_, MARROM)]):
        bx = x + 50 * S + j * 190 * S; bw = 130 * S
        h = v / vmax * altm
        d.rounded_rectangle([bx, by1 - h, bx + bw, by1], 8 * S, fill=cor)
        s = br(v, 1) + "%"; fn = sora(34, 700)
        d.text((bx + bw / 2 - d.textlength(s, font=fn) / 2, by1 - h - 48 * S), s, font=fn, fill=cor)
        fl = geist(25, 500)
        d.text((bx + bw / 2 - d.textlength(lab, font=fl) / 2, by1 + 12 * S), lab, font=fl, fill=TEXTO)
y += 470 * S
y = rich(d, M, y, [("Pelos estoques, a relação de equilíbrio fica entre ", False, TEXTO), ("2,34 e 2,52.", True, VERDE),
                   (" O que sustenta 2,88 é o fluxo: compras chinesas antecipadas e fundos comprados em soja. E fluxo muda mais rápido que estoque.", False, TEXTO)], 30)
salvar(im)

# ---------------------------------------------------------------- 6 histórico acima de 2,8
im, d = base("Fonte: CME Group (CBOT), pregões de 2011 a 2026 · Elaboração: AgroBasis")
y = 200 * S
y = rotulo(d, y, "O que a história mostra")
y = titulo(d, y, "Acima de 2,8, a relação costuma voltar. E quem cede mais é a soja")
y += 40 * S
cartao(d, M, y, W - M, y + 300 * S, "#EEF4E7")
d.text((M + 40 * S, y + 26 * S), "87%", font=sora(150, 700), fill=VERDE)
texto(d, M + 430 * S, y + 64 * S, "dos dias acima de 2,8 tinham relação menor 6 meses depois", geist(31, 600), TEXTO, W - 2 * M - 470 * S, 1.3)
y += 340 * S
d.text((M, y), "Variação média em 6 meses, a partir de relação acima de 2,8", font=geist(26, 500), fill=TEXTO2)
y += 60 * S
cw = (W - 2 * M - 60 * S) / 3
for i, (nome, v, cor) in enumerate([("Relação", "−6,9%", TEXTO), ("Soja", "−5,3%", MARROM), ("Milho", "+2,1%", VERDE)]):
    x = M + i * (cw + 30 * S)
    cartao(d, x, y, x + cw, y + 180 * S, "#FFFFFF", LINHA)
    d.text((x + 28 * S, y + 22 * S), nome, font=geist(26, 500), fill=TEXTO2)
    d.text((x + 26 * S, y + 66 * S), v, font=sora(62, 700), fill=cor)
y += 220 * S
texto(d, M, y, "Ressalva: foram só cinco episódios desde 2011. Em 2013/14, com estoque de soja mínimo nos EUA, a relação ficou alta por mais de um ano. Estatística não é previsão.", geist(25), TEXTO2, entre=1.36)
salvar(im)

# ---------------------------------------------------------------- 7 curva e área 2027
im, d = base("Fontes: CME Group (CBOT) 18/12/2026; farmdoc daily, Univ. de Illinois, 8/12/2026 · Elaboração: AgroBasis")
y = 200 * S
y = rotulo(d, y, "Safra 2027")
y = titulo(d, y, "O próprio mercado já precifica a volta")
y += 34 * S
y = texto(d, M, y, "Relação soja/milho por vencimento na CBOT", geist(28), TEXTO2) + 20 * S
itens = [("Mar/27", 2.88, "hoje"), ("Jul/27", 2.78, ""), ("Safra nova 27", 2.56, "nov ÷ dez"), ("2028", 2.47, "jul/28")]
gx0, gx1, gy1 = M, W - M, y + 430 * S
vmin, vmax = 2.0, 3.0
pyc = lambda v: gy1 - (v - vmin) / (vmax - vmin) * 380 * S
slot = (gx1 - gx0) / 4; bw = slot * 0.62
yr = pyc(2.5)
for i, (lab, v, sub) in enumerate(itens):
    x = gx0 + i * slot + (slot - bw) / 2
    cor = [VERDE, VERDE2, MARROM, VCLARO][i]
    d.rounded_rectangle([x, pyc(v), x + bw, gy1], 8 * S, fill=cor)
    s = br(v); fn = sora(40, 700)
    d.text((x + bw / 2 - d.textlength(s, font=fn) / 2, pyc(v) - (80 if i == 3 else 56) * S), s, font=fn, fill=cor if i < 3 else TEXTO2)
    fl = geist(23, 600)
    d.text((x + bw / 2 - d.textlength(lab, font=fl) / 2, gy1 + 12 * S), lab, font=fl, fill=TEXTO)
for xx in range(int(gx0), int(gx1), 22 * S):
    d.line([xx, yr, xx + 12 * S, yr], fill=MARROM, width=3 * S)
d.text((gx0, yr - 30 * S), "2,5", font=geist(20, 600), fill=MARROM)
y = gy1 + 70 * S
cartao(d, M, y, W - M, y + 210 * S, "#FDF8F4", "#ECDCCB")
rich(d, M + 34 * S, y + 26 * S, [("Nos EUA, a conta já favorece a soja: ", False, "#5B4636"), ("US$ 114 a 140 por acre", True, "#8A5A34"),
                                 (" a mais que o milho nos orçamentos de 2027 da Universidade de Illinois. Mais soja plantada tende a puxar a relação para baixo.", False, "#5B4636")], 28, W - 2 * M - 68 * S)
salvar(im)

# ---------------------------------------------------------------- 8 Brasil
im, d = base("Fonte: preços físicos AgroBasis de 10/12/2026; percentil desde jan/2020 · Elaboração: AgroBasis")
y = 200 * S
y = rotulo(d, y, "E no Brasil?")
y = titulo(d, y, "No físico, o sinal é o mesmo de Chicago")
y += 30 * S
y = texto(d, M, y, "Cada praça tem o seu nível normal. O que importa é comparar com o próprio histórico.", geist(28), TEXTO2) + 30 * S
for praca, rel, med, pct in [("Sorriso (MT)", 3.21, 2.53, 88), ("Rondonópolis (MT)", 3.05, 2.36, 94), ("Maringá (PR)", 2.68, 2.13, 96), ("Passo Fundo (RS)", 2.43, 2.00, 98)]:
    cartao(d, M, y, W - M, y + 136 * S)
    d.text((M + 32 * S, y + 24 * S), praca, font=sora(31, 700), fill=TEXTO)
    d.text((M + 32 * S, y + 74 * S), f"relação {br(rel)}  ·  normal {br(med)}", font=geist(25, 500), fill=TEXTO2)
    bx0, bx1 = W - M - 330 * S, W - M - 32 * S
    by = y + 92 * S
    d.rounded_rectangle([bx0, by, bx1, by + 18 * S], 9 * S, fill="#E3E9DF")
    d.rounded_rectangle([bx0, by, bx0 + (bx1 - bx0) * pct / 100, by + 18 * S], 9 * S, fill=VERDE)
    s = f"percentil {pct}"; fn = sora(26, 700)
    d.text((bx1 - d.textlength(s, font=fn), y + 34 * S), s, font=fn, fill=VERDE)
    y += 152 * S
y += 6 * S
rich(d, M, y, [("Milho barato frente à soja para quem compra ração. Para o milho de verão 2027/28, o sinal passa a ", False, TEXTO), ("favorecer a soja.", True, VERDE)], 28)
salvar(im)

# ---------------------------------------------------------------- 9 resumo + CTA
im, d = base("Conteúdo informativo. Não constitui recomendação de compra ou venda.")
y = 200 * S
y = rotulo(d, y, "Resumo")
y = titulo(d, y, "3 coisas para levar deste estudo", 58)
y += 40 * S
for i, t in enumerate(["A relação em 2,88 é sustentada por fluxo (China e fundos), não por falta de soja: pelos estoques, o equilíbrio fica entre 2,34 e 2,52.",
                       "Historicamente, acima de 2,8 a relação voltou, e o ajuste veio mais pela soja do que pelo milho.",
                       "A curva já aponta 2,56 na safra nova e 2,47 em 2028. O teste é o relatório de intenção de plantio dos EUA, no fim de março."]):
    d.ellipse([M, y, M + 64 * S, y + 64 * S], fill=VERDE)
    s = str(i + 1); fn = sora(34, 700)
    d.text((M + 32 * S - d.textlength(s, font=fn) / 2, y + 9 * S), s, font=fn, fill="#FFFFFF")
    y = texto(d, M + 92 * S, y + 6 * S, t, geist(30, 500), TEXTO, W - 2 * M - 92 * S, 1.34) + 34 * S
y += 10 * S
cartao(d, M, y, W - M, y + 210 * S, VERDE)
d.text((M + 40 * S, y + 34 * S), "Estudo completo e painel diário", font=sora(34, 700), fill="#FFFFFF")
d.text((M + 40 * S, y + 92 * S), "agrobasis.com.br/analises", font=geist(30, 600), fill="#D7E6C9")
d.text((M + 40 * S, y + 140 * S), "Link na bio · salve para consultar depois", font=geist(25, 400), fill="#D7E6C9")
salvar(im)

assert len(paginas) == TOTAL, len(paginas)
for i, p in enumerate(paginas, 1):
    p.save(OUT / f"relacao-soja-milho_{i:02d}.png")
paginas[0].save(OUT / "relacao-soja-milho.pdf", save_all=True, append_images=paginas[1:], resolution=150)
print("ok", OUT)
