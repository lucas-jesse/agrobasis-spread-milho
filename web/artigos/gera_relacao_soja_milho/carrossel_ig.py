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
OUT = Path("/home/claude/agrobasis-spread-milho/web/artigos/img/instagram-relacao-soja-milho-v2"); OUT.mkdir(parents=True, exist_ok=True)
ASSINATURA = "Lucas Jesse  ·  CNPI-P | CFP | Ancord Agro 100"
FONTE_PADRAO = "Fonte: CME Group (CBOT), fechamento de 18/12/2026 · Elaboração: AgroBasis"

sora = lambda t, w=700: ImageFont.truetype(str(A / f"sora-{w}.ttf"), int(t * S))
geist = lambda t, w=400: ImageFont.truetype(str(A / f"geist-sans-{w}.ttf"), int(t * S))
br = lambda v, c=2: f"{v:,.{c}f}".replace(",", "X").replace(".", ",").replace("X", ".")

lg = Image.open(A / "logo.png").convert("RGBA")
lg = lg.crop(lg.split()[3].point(lambda v: 255 if v > 24 else 0).getbbox())
LOGO = lg.resize((round(lg.width * 58 * S / lg.height), 58 * S), Image.LANCZOS)
TOTAL = 7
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


# ================================================================ versão Instagram (7 páginas, pouco texto, letra grande)
def centro(d, y, t, fonte, cor=TEXTO):
    d.text(((W - d.textlength(t, font=fonte)) / 2, y), t, font=fonte, fill=cor)


# 1 capa
im, d = base(capa=True)
y = 200 * S
y = rotulo(d, y, "Soja × milho em Chicago")
y = titulo(d, y, "Soja cara, milho barato: até quando?", 76)
y += 50 * S
d.text((M - 8 * S, y - 30 * S), "2,88", font=sora(270, 700), fill=TEXTO)
y += 300 * S
y = rich(d, M, y, [("1 bushel de soja paga ", False, TEXTO), ("2,88 de milho.", True, VERDE), (" A maior relação desde 2023.", False, TEXTO)], 40)
seta(d, H - 240 * S)
salvar(im)

# 2 por que subiu
im, d = base("Fonte: CME Group (CBOT), 1º vencimento, 18/12/2025 a 18/12/2026 · Elaboração: AgroBasis")
y = 200 * S
y = rotulo(d, y, "Em 12 meses")
y = titulo(d, y, "Não foi o milho que caiu. Foi a soja que subiu", 62)
y += 50 * S
for nome, v, cor, sub in [("Soja", "+19,5%", VERDE, "US$ 10,62 → 12,69"), ("Milho", "−0,7%", MARROM, "US$ 4,45 → 4,41")]:
    cartao(d, M, y, W - M, y + 230 * S)
    d.text((M + 40 * S, y + 36 * S), nome, font=sora(40, 700), fill=TEXTO)
    d.text((M + 40 * S, y + 100 * S), sub, font=geist(30, 500), fill=TEXTO2)
    fv = sora(110, 700)
    d.text((W - M - 40 * S - d.textlength(v, font=fv), y + 48 * S), v, font=fv, fill=cor)
    y += 260 * S
y += 20 * S
texto(d, M, y, "A China comprou cedo nos EUA. O milho sobra na América do Sul.", geist(38, 500), TEXTO, entre=1.3)
salvar(im)

# 3 estoques
im, d = base("Fonte: USDA PSD, WASDE de dezembro/2026 · Elaboração: AgroBasis")
y = 200 * S
y = rotulo(d, y, "O que dizem os estoques")
y = titulo(d, y, "Os estoques não justificam 2,88", 62)
y += 60 * S
cartao(d, M, y, W - M, y + 330 * S, "#EEF4E7")
centro(d, y + 40 * S, "2,34 a 2,52", sora(120, 700), VERDE)
centro(d, y + 210 * S, "seria a relação de equilíbrio", geist(36, 500), TEXTO)
centro(d, y + 258 * S, "pelos estoques de EUA e mundo", geist(30, 400), TEXTO2)
y += 390 * S
y = rich(d, M, y, [("No mundo, o milho está até mais apertado: ", False, TEXTO), ("21,6%", True, MARROM), (" do consumo em estoque, contra ", False, TEXTO), ("28,0%", True, VERDE), (" da soja.", False, TEXTO)], 38)
salvar(im)

# 4 história
im, d = base("Fonte: CME Group (CBOT), pregões de 2011 a 2026 · Elaboração: AgroBasis")
y = 200 * S
y = rotulo(d, y, "O que a história mostra")
y = titulo(d, y, "Acima de 2,8, a relação costuma cair", 62)
y += 30 * S
centro(d, y, "87%", sora(300, 700), VERDE)
y += 360 * S
centro(d, y, "dos dias acima de 2,8 tiveram relação", geist(38, 600), TEXTO)
centro(d, y + 52 * S, "menor 6 meses depois", geist(38, 600), TEXTO)
y += 150 * S
cw = (W - 2 * M - 30 * S) / 2
for i, (nome, v, cor) in enumerate([("Soja, em média", "−5,3%", MARROM), ("Milho, em média", "+2,1%", VERDE)]):
    x = M + i * (cw + 30 * S)
    cartao(d, x, y, x + cw, y + 170 * S)
    d.text((x + 34 * S, y + 26 * S), nome, font=geist(30, 500), fill=TEXTO2)
    d.text((x + 34 * S, y + 72 * S), v, font=sora(66, 700), fill=cor)
salvar(im)

# 5 curva
im, d = base("Fontes: CME Group (CBOT) 18/12/2026; farmdoc daily, Univ. de Illinois · Elaboração: AgroBasis")
y = 200 * S
y = rotulo(d, y, "Safra 2027")
y = titulo(d, y, "O mercado já aposta na volta", 62)
y += 40 * S
itens = [("Hoje", 2.88, VERDE), ("Safra 2027", 2.56, VERDE2), ("2028", 2.47, MARROM)]
gy1 = y + 560 * S; vmin, vmax = 1.8, 3.0
pyc = lambda v: gy1 - (v - vmin) / (vmax - vmin) * 500 * S
slot = (W - 2 * M) / 3; bw = slot * 0.66
for i, (lab, v, cor) in enumerate(itens):
    x = M + i * slot + (slot - bw) / 2
    d.rounded_rectangle([x, pyc(v), x + bw, gy1], 12 * S, fill=cor)
    s = br(v); fn = sora(64, 700)
    d.text((x + bw / 2 - d.textlength(s, font=fn) / 2, pyc(v) - 84 * S), s, font=fn, fill=cor)
    fl = sora(32, 700)
    d.text((x + bw / 2 - d.textlength(lab, font=fl) / 2, gy1 + 18 * S), lab, font=fl, fill=TEXTO)
y = gy1 + 100 * S
texto(d, M, y, "Nos EUA, plantar soja em 2027 já paga mais que milho. Mais soja tende a baixar a relação.", geist(36, 500), TEXTO, entre=1.3)
salvar(im)

# 6 Brasil
im, d = base("Fonte: preços físicos AgroBasis de 10/12/2026; percentil desde jan/2020 · Elaboração: AgroBasis")
y = 200 * S
y = rotulo(d, y, "E no Brasil?")
y = titulo(d, y, "Nas praças, o sinal é o mesmo", 62)
y += 30 * S
y = texto(d, M, y, "Relação soja/milho no físico, comparada com o histórico de cada praça", geist(30, 400), TEXTO2, entre=1.3) + 30 * S
for praca, rel, pct in [("Sorriso (MT)", 3.21, 88), ("Rondonópolis (MT)", 3.05, 94), ("Maringá (PR)", 2.68, 96), ("Passo Fundo (RS)", 2.43, 98)]:
    cartao(d, M, y, W - M, y + 136 * S)
    d.text((M + 36 * S, y + 20 * S), praca, font=sora(36, 700), fill=TEXTO)
    d.text((M + 36 * S, y + 76 * S), f"relação {br(rel)}", font=geist(30, 500), fill=TEXTO2)
    s = f"{pct}%"; fn = sora(62, 700)
    d.text((W - M - 36 * S - d.textlength(s, font=fn), y + 26 * S), s, font=fn, fill=VERDE)
    y += 152 * S
texto(d, M, y, "% = quanto do histórico ficou abaixo de hoje", geist(26, 400), TEXTO2)
salvar(im)

# 7 régua para salvar + pergunta
im, d = base("Conteúdo informativo. Não constitui recomendação de compra ou venda.")
y = 200 * S
y = rotulo(d, y, "Salve para consultar")
y = titulo(d, y, "Como ler a relação soja/milho", 62)
y += 24 * S
for faixa_, desc, cor, fundo in [("Abaixo de 2,2", "milho paga mais", MARROM, "#F6EEE6"), ("2,2 a 2,5", "equilíbrio", TEXTO2, FAIXA), ("Acima de 2,5", "soja paga mais", VERDE, "#E6F0DD")]:
    cartao(d, M, y, W - M, y + 116 * S, fundo)
    d.text((M + 40 * S, y + 30 * S), faixa_, font=sora(46, 700), fill=cor)
    fd = geist(36, 500)
    d.text((W - M - 40 * S - d.textlength(desc, font=fd), y + 38 * S), desc, font=fd, fill=TEXTO)
    y += 132 * S
centro(d, y + 6 * S, "Hoje: 2,88", sora(44, 700), VERDE)
y += 86 * S
cartao(d, M, y, W - M, y + 240 * S, VERDE)
d.text((M + 44 * S, y + 36 * S), "Você vai plantar mais soja", font=sora(40, 700), fill="#FFFFFF")
d.text((M + 44 * S, y + 90 * S), "ou mais milho? Comente.", font=sora(40, 700), fill="#FFFFFF")
d.text((M + 44 * S, y + 168 * S), "Estudo completo: link na bio", font=geist(32, 500), fill="#D7E6C9")
salvar(im)

assert len(paginas) == TOTAL, len(paginas)
for i, p in enumerate(paginas, 1):
    p.save(OUT / f"relacao-soja-milho-ig_{i:02d}.png")
print("ok")
