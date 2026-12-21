from PIL import Image, ImageDraw, ImageFont
A = '/home/claude/agrobasis-spread-milho/fechamento/assets/'
F = lambda n, s: ImageFont.truetype(A + n, s)
W, H = 1200, 630
VD, VC, DR, BG, TX, MT = (30, 72, 18), (84, 147, 27), (161, 113, 73), (247, 249, 244), (29, 36, 32), (107, 117, 109)
im = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(im)
d.rectangle([0, 0, W, 12], fill=VC)
d.text((64, 58), 'ESTUDO · SOJA E MILHO EM CHICAGO', font=F('sora-600.ttf', 26), fill=VC)
d.text((64, 100), 'Relação soja/milho em 2,88:', font=F('sora-700.ttf', 56), fill=VD)
d.text((64, 168), 'a maior desde 2023', font=F('sora-700.ttf', 56), fill=VD)
cards = [('1º vencimento', '2,88', 'percentil 98 em 10 anos', VD), ('Safra nova 2027', '2,56', 'média histórica: 2,41', DR),
         ('Contratos de 2028', '2,47', 'mercado já precifica a volta', MT)]
x = 64; w = (W - 128 - 40) // 3
for t, v, dv, c in cards:
    d.rounded_rectangle([x, 290, x + w, 500], 22, fill=(255, 255, 255), outline=(225, 231, 222), width=2)
    d.text((x + 28, 318), t, font=F('geist-sans-500.ttf', 25), fill=MT)
    d.text((x + 28, 362), v, font=F('sora-700.ttf', 72), fill=TX)
    d.text((x + 28, 450), dv, font=F('sora-600.ttf', 22), fill=c)
    x += w + 20
d.text((64, 548), 'Preço da soja ÷ preço do milho · CBOT, 18/12/2026', font=F('geist-sans-500.ttf', 24), fill=MT)
lg = Image.open(A + 'logo.png').convert('RGBA'); lg = lg.resize((240, int(240 * lg.height / lg.width)), Image.LANCZOS)
im.paste(lg, (W - 64 - lg.width, 538), lg)
im.save('/home/claude/estudo/relacao-soja-milho-capa.jpg', quality=88)
