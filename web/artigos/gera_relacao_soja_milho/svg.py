# Gráficos SVG puros no padrão dos artigos AgroBasis (640x320)
FONT = 'Sora, Arial, sans-serif'
X0, X1, Y0, Y1 = 48, 624, 18, 280


def br(v, d=1):
    s = f'{v:,.{d}f}'
    return s.replace(',', 'X').replace('.', ',').replace('X', '.')


def _eixo(vmin, vmax, passo, fmt):
    out = []
    v = vmin
    while v <= vmax + 1e-9:
        y = Y1 - (v - vmin) / (vmax - vmin) * (Y1 - Y0)
        out.append(f'<line x1="{X0}" x2="{X1}" y1="{y:.1f}" y2="{y:.1f}" stroke="#EEF1ED"/>'
                   f'<text x="42" y="{y+4:.1f}" text-anchor="end" font-size="11" fill="#8a8a8a" font-family="{FONT}">{fmt(v)}</text>')
        v += passo
    return ''.join(out)


def svg(corpo, label):
    return (f'<svg viewBox="0 0 640 320" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:auto;" '
            f'role="img" aria-label="{label}">{corpo}</svg>')


def barras(rotulos, valores, vmin, vmax, passo, fmt, label, destaque=None, cores=None, ref=None, casas=1, fonte_rot=10):
    """barras verticais; destaque = índice em verde escuro; ref = (valor, cor) linha tracejada"""
    n = len(valores); slot = (X1 - X0) / n; w = slot * 0.66
    c = [_eixo(vmin, vmax, passo, fmt)]
    for i, (r, v) in enumerate(zip(rotulos, valores)):
        x = X0 + i * slot + (slot - w) / 2
        y = Y1 - (v - vmin) / (vmax - vmin) * (Y1 - Y0)
        cor = (cores[i] if cores else ('#1E4812' if i == destaque else '#A9C79A'))
        c.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{Y1-y:.1f}" rx="3" fill="{cor}"/>')
        c.append(f'<text x="{x+w/2:.1f}" y="{y-5:.1f}" text-anchor="middle" font-size="{fonte_rot}" font-weight="700" fill="#222" font-family="{FONT}">{br(v, casas)}</text>')
        c.append(f'<text x="{x+w/2:.1f}" y="296" text-anchor="middle" font-size="{fonte_rot}" fill="#5b5b5b" font-family="{FONT}">{r}</text>')
    if ref:
        y = Y1 - (ref[0] - vmin) / (vmax - vmin) * (Y1 - Y0)
        c.append(f'<line x1="{X0}" x2="{X1}" y1="{y:.1f}" y2="{y:.1f}" stroke="{ref[1]}" stroke-dasharray="6 5" stroke-width="1.6"/>')
    return svg(''.join(c), label)


def horizontais(itens, vmax, label, unidade='', cx=330):
    """itens: (rotulo, valor) com valores positivos e negativos, centro no meio"""
    n = len(itens); h = 300 / n; esc = 250 / vmax
    c = [f'<line x1="{cx}" x2="{cx}" y1="6" y2="306" stroke="#cfd6cf"/>']
    for i, (r, v) in enumerate(itens):
        y = 8 + i * h; bh = h * 0.62; yc = y + bh / 2 + 4.5
        cor = '#1E4812' if v > 0 else '#A17149'
        w = abs(v) * esc
        if v >= 0:
            c.append(f'<rect x="{cx}" y="{y:.1f}" width="{w:.1f}" height="{bh:.1f}" rx="4" fill="{cor}"/>')
            c.append(f'<text x="{cx+w+8:.1f}" y="{yc:.1f}" font-size="12.5" font-weight="700" fill="{cor}" font-family="{FONT}">+{br(v)}{unidade}</text>')
            c.append(f'<text x="{cx-10}" y="{yc:.1f}" text-anchor="end" font-size="13" font-weight="600" fill="#222" font-family="Geist,Arial">{r}</text>')
        else:
            c.append(f'<rect x="{cx-w:.1f}" y="{y:.1f}" width="{w:.1f}" height="{bh:.1f}" rx="4" fill="{cor}"/>')
            c.append(f'<text x="{cx-w-8:.1f}" y="{yc:.1f}" text-anchor="end" font-size="12.5" font-weight="700" fill="{cor}" font-family="{FONT}">−{br(-v)}{unidade}</text>')
            c.append(f'<text x="{cx+10}" y="{yc:.1f}" font-size="13" font-weight="600" fill="#222" font-family="Geist,Arial">{r}</text>')
    return svg(''.join(c), label)


def linhas(rotulos, series, vmin, vmax, passo, fmt, label, casas=1, mostrar_rot=None):
    """series: lista de (valores, cor, largura, rotulo_final)"""
    n = len(rotulos)
    px = lambda i: X0 + 20 + i * (X1 - X0 - 70) / (n - 1)
    py = lambda v: Y1 - (v - vmin) / (vmax - vmin) * (Y1 - Y0)
    c = [_eixo(vmin, vmax, passo, fmt)]
    for vals, cor, lw, fim in series:
        pts = ' '.join(f'{px(i):.1f},{py(v):.1f}' for i, v in enumerate(vals))
        c.append(f'<polyline fill="none" stroke="{cor}" stroke-width="{lw}" points="{pts}"/>')
        i = n - 1
        c.append(f'<circle cx="{px(i):.1f}" cy="{py(vals[-1]):.1f}" r="4.5" fill="#fff" stroke="{cor}" stroke-width="2.4"/>')
        c.append(f'<text x="{px(i)+9:.1f}" y="{py(vals[-1])+4:.1f}" font-size="12.5" font-weight="700" fill="{cor}" font-family="{FONT}">{fim}</text>')
    passo_rot = mostrar_rot or 1
    for i, r in enumerate(rotulos):
        if i % passo_rot == 0 or i == n - 1:
            c.append(f'<text x="{px(i):.1f}" y="296" text-anchor="middle" font-size="10.5" fill="#5b5b5b" font-family="{FONT}">{r}</text>')
    return svg(''.join(c), label)


def agrupadas(grupos, nomes, cores, valores, vmin, vmax, passo, fmt, label, casas=1):
    """grupos: rótulos no eixo x; valores[g][s]"""
    ng, ns = len(grupos), len(nomes); slot = (X1 - X0) / ng; w = slot * 0.8 / ns
    c = [_eixo(vmin, vmax, passo, fmt)]
    for g in range(ng):
        x0 = X0 + g * slot + slot * 0.1
        for s in range(ns):
            v = valores[g][s]; x = x0 + s * w
            y = Y1 - (v - vmin) / (vmax - vmin) * (Y1 - Y0)
            c.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w-2:.1f}" height="{Y1-y:.1f}" rx="3" fill="{cores[s]}"/>')
            c.append(f'<text x="{x+(w-2)/2:.1f}" y="{y-5:.1f}" text-anchor="middle" font-size="10" font-weight="700" fill="#222" font-family="{FONT}">{br(v, casas)}</text>')
        c.append(f'<text x="{X0+g*slot+slot/2:.1f}" y="296" text-anchor="middle" font-size="12" font-weight="600" fill="#222" font-family="{FONT}">{grupos[g]}</text>')
    return svg(''.join(c), label)
