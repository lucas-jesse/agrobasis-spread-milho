# Card "WASDE de dezembro: o que mudou" (1080x1350, padrão AgroBasis)
from PIL import Image, ImageDraw, ImageFont

A = '/home/claude/agrobasis-spread-milho/fechamento/assets/'
W, H = 1080, 1350
VD, VC, DR, BG, TX, MT = (30, 72, 18), (84, 147, 27), (161, 113, 73), (247, 249, 244), (29, 36, 32), (107, 117, 109)
VERM, AZ = (176, 70, 50), (47, 111, 181)
F = lambda n, s: ImageFont.truetype(A + n, s)
fT, fS, fH, fL, fV, fD, fB = (F('sora-700.ttf', 60), F('geist-sans-500.ttf', 30), F('sora-700.ttf', 38),
                              F('geist-sans-500.ttf', 29), F('sora-600.ttf', 30), F('sora-700.ttf', 28), F('sora-600.ttf', 22))

im = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(im)
d.rectangle([0, 0, W, 12], fill=VC)
d.text((60, 52), 'USDA · WASDE 10/12/2026', font=F('sora-600.ttf', 26), fill=VC)
d.text((60, 92), 'O que mudou em dezembro', font=fT, fill=VD)
d.text((60, 168), 'Safra 2026/27 · milhões de toneladas · variação contra novembro', font=fS, fill=MT)

def delta(v):
    if v == 0: return '=', MT
    return (f'{v:+.1f}'.replace('.', ','), (VERM if v < 0 else AZ))

def bloco(y, nome, selo, cor_selo, linhas):
    h = 70 + 50 * len(linhas) + 18
    d.rounded_rectangle([40, y, W - 40, y + h], 26, fill=(255, 255, 255), outline=(225, 231, 222), width=2)
    d.text((72, y + 22), nome, font=fH, fill=VD)
    tw = d.textlength(selo, font=fB) + 36
    d.rounded_rectangle([W - 72 - tw, y + 26, W - 72, y + 66], 20, fill=cor_selo)
    d.text((W - 72 - tw + 18, y + 33), selo, font=fB, fill=(255, 255, 255))
    yy = y + 86
    for rot, val, var, nota in linhas:
        d.text((72, yy), rot, font=fL, fill=TX)
        xv = 640
        d.text((xv, yy - 1), val, font=fV, fill=TX, anchor='ra')
        s, c = delta(var)
        d.text((xv + 22, yy - 1), s, font=fD, fill=c)
        if nota: d.text((xv + 120, yy + 3), nota, font=F('geist-sans-500.ttf', 23), fill=MT)
        yy += 50
    return y + h + 22

y = 240
y = bloco(y, 'Milho', 'Baixista para Chicago', DR, [
    ('EUA · exportação', '80,7', -2.5, '≈ −100 mi bushels'),
    ('EUA · estoque final', '47,2', 2.5, 'esperado: 45,3'),
    ('Mundo · produção', '1.282,1', -9.5, 'Índia −4,0 · Etiópia −2,0'),
    ('Mundo · estoque final', '281,4', -0.6, 'esperado: 282,4'),
    ('Brasil · produção', '141,0', 0, 'exportação 43,0 (=)'),
])
y = bloco(y, 'Soja', 'Neutro', MT, [
    ('EUA · exportação', '47,4', 0.5, 'esmagamento cortado'),
    ('EUA · estoque final', '8,2', 0, 'em linha com o mercado'),
    ('Brasil · produção', '186,0', 0, 'Argentina 50,0 (=)'),
])
y = bloco(y, 'Trigo', 'Mais oferta no mundo', DR, [
    ('Brasil · produção', '5,0', -0.8, 'importação 8,0 (+0,5)'),
    ('Argentina · produção', '24,0', 1.0, 'exportação 17,5 (+1,0)'),
    ('Mundo · estoque final', '282,9', 2.1, 'esperado: 281,5'),
])

d.rounded_rectangle([40, y, W - 40, y + 104], 26, fill=(233, 241, 226))
d.text((72, y + 18), 'Leitura AgroBasis', font=F('sora-700.ttf', 24), fill=VC)
d.text((72, y + 54), 'EUA vendem menos milho, mas o estoque mundial veio abaixo do esperado.', font=F('geist-sans-500.ttf', 25), fill=TX)
d.line([60, H - 96, W - 60, H - 96], fill=(222, 228, 219), width=2)
d.text((60, H - 70), 'Fonte: USDA WASDE e PSD · expectativa: pesquisa Dow Jones', font=F('geist-sans-500.ttf', 22), fill=MT)
lg = Image.open(A + 'logo.png').convert('RGBA'); lg = lg.resize((220, int(220 * lg.height / lg.width)), Image.LANCZOS)
im.paste(lg, (W - 60 - lg.width, H - 80), lg)
print('altura usada até', y)
im.save('/home/claude/wasde/card_wasde_dez26.png')
