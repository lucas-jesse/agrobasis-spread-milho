# Gráficos SVG do estudo da relação soja/milho (padrão AgroBasis, 640x320)
import json
import pandas as pd
from svg import svg, br, FONT, X0, X1, Y0, Y1

D = json.load(open('/home/claude/agrobasis-spread-milho/dados/interculturas.json'))
S = pd.DataFrame({k: D['serie'][k] for k in ['zs', 'zc']}, index=pd.to_datetime(D['serie']['datas']))
S['sm'] = S.zs / S.zc
MED = float(S.sm.median())


def eixo(vmin, vmax, passo, fmt, x0=X0, x1=X1):
    out, v = [], vmin
    while v <= vmax + 1e-9:
        y = Y1 - (v - vmin) / (vmax - vmin) * (Y1 - Y0)
        out.append(f'<line x1="{x0}" x2="{x1}" y1="{y:.1f}" y2="{y:.1f}" stroke="#EEF1ED"/>'
                   f'<text x="{x0-6}" y="{y+4:.1f}" text-anchor="end" font-size="11" fill="#8a8a8a" font-family="{FONT}">{fmt(v)}</text>')
        v += passo
    return ''.join(out)


def faixa(vmin, vmax, a, b, cor, txt=None, x0=X0, x1=X1):
    ya = Y1 - (a - vmin) / (vmax - vmin) * (Y1 - Y0)
    yb = Y1 - (b - vmin) / (vmax - vmin) * (Y1 - Y0)
    o = f'<rect x="{x0}" y="{yb:.1f}" width="{x1-x0}" height="{ya-yb:.1f}" fill="{cor}"/>'
    if txt:
        o += f'<text x="{x0+6}" y="{ya-5:.1f}" font-size="10.5" fill="#6b7a6b" stroke="#fff" stroke-width="3.5" paint-order="stroke" font-family="{FONT}">{txt}</text>'
    return o


def linha_ref(vmin, vmax, v, cor, txt, x0=X0, x1=X1, dy=-6):
    y = Y1 - (v - vmin) / (vmax - vmin) * (Y1 - Y0)
    o = f'<line x1="{x0}" x2="{x1}" y1="{y:.1f}" y2="{y:.1f}" stroke="{cor}" stroke-dasharray="6 5" stroke-width="1.5"/>'
    if txt:
        o += f'<text x="{x1-4}" y="{y+dy:.1f}" text-anchor="end" font-size="10.5" font-weight="600" fill="{cor}" stroke="#fff" stroke-width="3.5" paint-order="stroke" font-family="{FONT}">{txt}</text>'
    return o


f2 = lambda v: br(v, 1)


def g_anual():
    """média anual do 1º vencimento, com mínima e máxima do ano"""
    a = S.sm.groupby(S.index.year).agg(['mean', 'min', 'max'])
    vmin, vmax = 1.6, 3.4
    n = len(a); slot = (X1 - X0) / n; w = slot * 0.5
    py = lambda v: Y1 - (v - vmin) / (vmax - vmin) * (Y1 - Y0)
    c = [faixa(vmin, vmax, 2.2, 2.5, '#F3F7EF', 'faixa de equilíbrio 2,2 a 2,5'), eixo(vmin, vmax, 0.2, lambda v: br(v, 1))]
    c.append(linha_ref(vmin, vmax, MED, '#A17149', f'mediana 2011-2026: {br(MED, 2)}', dy=14))
    for i, (ano, r) in enumerate(a.iterrows()):
        cx = X0 + i * slot + slot / 2
        cor = '#1E4812' if ano == a.index[-1] else '#7FA968'
        c.append(f'<line x1="{cx:.1f}" x2="{cx:.1f}" y1="{py(r["max"]):.1f}" y2="{py(r["min"]):.1f}" stroke="#c9d4c6" stroke-width="2"/>')
        c.append(f'<rect x="{cx-w/2:.1f}" y="{py(r["mean"])-3:.1f}" width="{w:.1f}" height="6" rx="2" fill="{cor}"/>')
        c.append(f'<text x="{cx:.1f}" y="{py(r["max"])-6:.1f}" text-anchor="middle" font-size="9.5" font-weight="700" fill="#222" stroke="#fff" stroke-width="3.5" paint-order="stroke" font-family="{FONT}">{br(r["mean"], 2)}</text>')
        c.append(f'<text x="{cx:.1f}" y="296" text-anchor="middle" font-size="10" fill="#5b5b5b" font-family="{FONT}">{str(ano)[-2:]}</text>')
    return svg(''.join(c), 'Relação soja/milho em Chicago, média anual de 2011 a 2026')


def g_24m():
    m = S.sm.resample('ME').last().loc['2025-01':]
    m.iloc[-1] = S.sm.iloc[-1]
    vmin, vmax = 2.0, 3.0
    n = len(m)
    px = lambda i: X0 + 14 + i * (X1 - X0 - 64) / (n - 1)
    py = lambda v: Y1 - (v - vmin) / (vmax - vmin) * (Y1 - Y0)
    c = [faixa(vmin, vmax, 2.2, 2.5, '#F3F7EF', 'equilíbrio'), eixo(vmin, vmax, 0.2, lambda v: br(v, 1))]
    c.append(linha_ref(vmin, vmax, MED, '#A17149', f'mediana {br(MED, 2)}', dy=14))
    pts = ' '.join(f'{px(i):.1f},{py(v):.1f}' for i, v in enumerate(m))
    c.append(f'<polyline fill="none" stroke="#1E4812" stroke-width="2.6" points="{pts}"/>')
    for i, v in enumerate(m):
        c.append(f'<circle cx="{px(i):.1f}" cy="{py(v):.1f}" r="2.6" fill="#1E4812"/>')
    c.append(f'<circle cx="{px(n-1):.1f}" cy="{py(m.iloc[-1]):.1f}" r="5" fill="#fff" stroke="#1E4812" stroke-width="2.6"/>')
    c.append(f'<text x="{px(n-1)+8:.1f}" y="{py(m.iloc[-1])+4:.1f}" font-size="12.5" font-weight="700" fill="#1E4812" font-family="{FONT}">{br(m.iloc[-1], 2)}</text>')
    meses = 'JFMAMJJASOND'
    for i, t in enumerate(m.index):
        lab = meses[t.month - 1] + ("/" + str(t.year)[-2:] if t.month == 1 else '')
        c.append(f'<text x="{px(i):.1f}" y="296" text-anchor="middle" font-size="10" fill="#5b5b5b" font-family="{FONT}">{lab}</text>')
    return svg(''.join(c), 'Relação soja/milho mês a mês, janeiro de 2025 a dezembro de 2026')


def g_curva():
    itens = [(c['rotulo'], c['sm']) for c in D['curva']]
    vmin, vmax = 2.0, 3.0
    n = len(itens); slot = (X1 - X0) / n; w = slot * 0.62
    py = lambda v: Y1 - (v - vmin) / (vmax - vmin) * (Y1 - Y0)
    c = [eixo(vmin, vmax, 0.2, lambda v: br(v, 1))]
    c.append(linha_ref(vmin, vmax, 2.5, '#A17149', ''))
    for i, (r, v) in enumerate(itens):
        x = X0 + i * slot + (slot - w) / 2
        cor = '#1E4812' if 'X/Z 27' in r else ('#7FA968' if '27' in r else '#C9D9BE')
        c.append(f'<rect x="{x:.1f}" y="{py(v):.1f}" width="{w:.1f}" height="{Y1-py(v):.1f}" rx="3" fill="{cor}"/>')
        c.append(f'<text x="{x+w/2:.1f}" y="{py(v)-5:.1f}" text-anchor="middle" font-size="10.5" font-weight="700" fill="#222" font-family="{FONT}">{br(v, 2)}</text>')
        c.append(f'<text x="{x+w/2:.1f}" y="296" text-anchor="middle" font-size="9.5" fill="#5b5b5b" font-family="{FONT}">{r}</text>')
    return svg(''.join(c), 'Relação soja/milho por vencimento na CBOT')


def g_area(anos, feb, darea):
    """barras: variação da área de soja menos a do milho nos EUA (mi ha); rótulo com a relação de fevereiro"""
    vmin, vmax = -6, 6
    n = len(anos); slot = (X1 - X0) / n; w = slot * 0.6
    py = lambda v: 24 + (vmax - v) / (vmax - vmin) * 236
    c = []
    for v in range(vmin, vmax + 1, 2):
        c.append(f'<line x1="{X0}" x2="{X1}" y1="{py(v):.1f}" y2="{py(v):.1f}" stroke="{"#cfd6cf" if v == 0 else "#EEF1ED"}"/>'
                 f'<text x="{X0-6}" y="{py(v)+4:.1f}" text-anchor="end" font-size="11" fill="#8a8a8a" font-family="{FONT}">{"+" if v > 0 else ""}{v}</text>')
    for i, (a, f, d) in enumerate(zip(anos, feb, darea)):
        x = X0 + i * slot + (slot - w) / 2
        cor = '#1E4812' if d > 0 else '#A17149'
        y0, y1 = sorted([py(0), py(d)])
        c.append(f'<rect x="{x:.1f}" y="{y0:.1f}" width="{w:.1f}" height="{y1-y0:.1f}" rx="3" fill="{cor}"/>')
        ty = py(d) - 6 if d > 0 else py(d) + 15
        c.append(f'<text x="{x+w/2:.1f}" y="{ty:.1f}" text-anchor="middle" font-size="10.5" font-weight="700" fill="{cor}" font-family="{FONT}">{("+" if d > 0 else "−")}{br(abs(d), 1)}</text>')
        fcor = '#1E4812' if f >= 2.45 else ('#A17149' if f < 2.35 else '#5b5b5b')
        c.append(f'<text x="{x+w/2:.1f}" y="284" text-anchor="middle" font-size="10.5" fill="#5b5b5b" font-family="{FONT}">{a}</text>')
        c.append(f'<text x="{x+w/2:.1f}" y="302" text-anchor="middle" font-size="11" font-weight="700" fill="{fcor}" font-family="{FONT}">{br(f, 2)}</text>')
    c.append(f'<text x="{X0-6}" y="302" text-anchor="end" font-size="9.5" fill="#8a8a8a" font-family="{FONT}">fev.</text>')
    return svg(''.join(c), 'Variação da área de soja menos milho nos EUA e relação de safra nova em fevereiro')
