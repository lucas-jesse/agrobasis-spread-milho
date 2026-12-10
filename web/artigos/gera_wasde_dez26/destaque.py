# Imagem de destaque 1200x630 do artigo do WASDE de dezembro
from PIL import Image, ImageDraw, ImageFont
A = '/home/claude/agrobasis-spread-milho/fechamento/assets/'
F = lambda n, s: ImageFont.truetype(A + n, s)
W, H = 1200, 630
VD, VC, DR, BG, TX, MT = (30, 72, 18), (84, 147, 27), (161, 113, 73), (247, 249, 244), (29, 36, 32), (107, 117, 109)
im = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(im)
d.rectangle([0, 0, W, 12], fill=VC)
d.text((64, 58), 'USDA · WASDE DE DEZEMBRO DE 2026', font=F('sora-600.ttf', 26), fill=VC)
d.text((64, 100), 'EUA exportam menos milho,', font=F('sora-700.ttf', 58), fill=VD)
d.text((64, 170), 'mas o mundo segue apertado', font=F('sora-700.ttf', 58), fill=VD)
cards = [('Exportação dos EUA', '80,6', '−2,5 mi t', DR), ('Estoque dos EUA', '47,2', '+2,5 mi t', DR),
         ('Estoque mundial', '281,4', '−0,6 mi t', VD)]
x = 64; w = (W - 128 - 40) // 3
for t, v, dv, c in cards:
    d.rounded_rectangle([x, 290, x + w, 500], 22, fill=(255, 255, 255), outline=(225, 231, 222), width=2)
    d.text((x + 28, 318), t, font=F('geist-sans-500.ttf', 25), fill=MT)
    d.text((x + 28, 362), v, font=F('sora-700.ttf', 72), fill=TX)
    d.text((x + 28, 450), dv + ' no mês', font=F('sora-600.ttf', 26), fill=c)
    x += w + 20
d.text((64, 548), 'Safra 2026/27 · milhões de toneladas', font=F('geist-sans-500.ttf', 24), fill=MT)
lg = Image.open(A + 'logo.png').convert('RGBA'); lg = lg.resize((240, int(240 * lg.height / lg.width)), Image.LANCZOS)
im.paste(lg, (W - 64 - lg.width, 538), lg)
im.save('/home/claude/wasde/usda-dezembro-2026.png')
