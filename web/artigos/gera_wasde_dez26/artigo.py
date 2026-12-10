# Gera o artigo "USDA dezembro 2026" a partir dos JSON do PSD (mesmos dados dos painéis)
import json, subprocess, re, sys
sys.path.insert(0, '/home/claude/wasde')
from svg import barras, horizontais, linhas, agrupadas, br

R = '/home/claude/agrobasis-spread-milho/'
ANT = '9605277'  # commit com o WASDE de novembro
def ld(c, rev=None):
    if rev: return json.loads(subprocess.check_output(['git', '-C', R, 'show', f'{rev}:dados/usda/{c}.json']))
    return json.load(open(R + f'dados/usda/{c}.json'))

M, MO, S, T = ld('milho'), ld('milho', ANT), ld('soja'), ld('trigo')
anos = M['anos']; rot = lambda a: f'{str(a)[2:]}/{str(a+1)[2:]}'
P = M['produtos']['grao']['paises']; PO = MO['produtos']['grao']['paises']
d = lambda p, v, i=-1, src=P: src[p]['dados'][v][i] / 1000
su = lambda p, i, src=P: src[p]['dados']['estoque_final'][i] / (src[p]['dados']['consumo'][i] + src[p]['dados']['exportacao'][i]) * 100

# ---------- gráfico 1: estoque/uso do milho nos EUA ----------
idx = list(range(-13, 0))
v_su = [su('US', i) for i in idx]
media5 = sum(su('US', i) for i in range(-6, -1)) / 5
g1 = barras([rot(anos[i]) for i in idx], v_su, 0, 18, 3, lambda v: f'{v:.0f}%',
            'Estoque final sobre uso do milho nos EUA', destaque=len(idx) - 1, ref=(media5, '#A17149'))

# ---------- gráfico 2: exportação de milho dos EUA ----------
idx2 = list(range(-11, 0))
g2 = barras([rot(anos[i]) for i in idx2], [d('US', 'exportacao', i) for i in idx2], 0, 100, 20, lambda v: f'{v:.0f}',
            'Exportação de milho dos EUA', destaque=len(idx2) - 1)

# ---------- gráfico 3: revisões da produção mundial de milho ----------
rev = []
for p in P:
    if p == 'WD': continue
    a, b = d(p, 'producao'), d(p, 'producao', src=PO)
    if abs(a - b) >= 0.3: rev.append((P[p]['nome'], round(a - b, 1)))
rev.sort(key=lambda x: x[1])
g3 = horizontais(rev, 4.4, 'Revisão da produção de milho por país', cx=440)

# ---------- gráfico 4: estoque/consumo mundo e fora da China ----------
W, C = P['WD']['dados'], P['CH']['dados']
idx4 = list(range(-15, 0))
sc_w = [W['estoque_final'][i] / W['consumo'][i] * 100 for i in idx4]
sc_x = [(W['estoque_final'][i] - C['estoque_final'][i]) / (W['consumo'][i] - C['consumo'][i]) * 100 for i in idx4]
g4 = linhas([rot(anos[i]) for i in idx4], [(sc_w, '#1E4812', 3, f'{br(sc_w[-1])}%'), (sc_x, '#A17149', 3, f'{br(sc_x[-1])}%')],
            0, 35, 5, lambda v: f'{v:.0f}%', 'Estoque de milho sobre consumo, mundo e fora da China', mostrar_rot=2)

# ---------- gráfico 5: exportadores de milho ----------
exps = [('EUA', 'US', '#2F6FB5'), ('Brasil', 'BR', '#1E4812'), ('Argentina', 'AR', '#A17149'), ('Ucrânia', 'UP', '#9C8A1E')]
g5 = agrupadas([rot(anos[i]) for i in (-3, -2, -1)], [e[0] for e in exps], [e[2] for e in exps],
               [[d(e[1], 'exportacao', i) for e in exps] for i in (-3, -2, -1)], 0, 100, 20, lambda v: f'{v:.0f}',
               'Exportação de milho dos principais exportadores')

# ---------- gráfico 6: soja, exportação Brasil x EUA ----------
SP = S['produtos']['grao']['paises']; sanos = S['anos']; idx6 = list(range(-11, 0))
sbr = [SP['BR']['dados']['exportacao'][i] / 1000 for i in idx6]; sus = [SP['US']['dados']['exportacao'][i] / 1000 for i in idx6]
g6 = linhas([rot(sanos[i]) for i in idx6], [(sbr, '#1E4812', 3, br(sbr[-1])), (sus, '#2F6FB5', 3, br(sus[-1]))],
            0, 140, 20, lambda v: f'{v:.0f}', 'Exportação de soja do Brasil e dos EUA')

# ---------- gráfico 7: trigo no Brasil, produção x importação ----------
TP = T['produtos']['grao']['paises']; tanos = T['anos']; idx7 = list(range(-10, 0))
g7 = agrupadas([str(tanos[i]) for i in idx7], ['Produção', 'Importação'], ['#1E4812', '#A17149'],
               [[TP['BR']['dados']['producao'][i] / 1000, TP['BR']['dados']['importacao'][i] / 1000] for i in idx7],
               0, 12, 3, lambda v: f'{v:.0f}', 'Trigo no Brasil: produção e importação')

# números usados no texto
N = dict(
    us_exp=d('US', 'exportacao'), us_exp_o=d('US', 'exportacao', src=PO), us_exp_ant=d('US', 'exportacao', -2),
    us_ef=d('US', 'estoque_final'), us_ef_o=d('US', 'estoque_final', src=PO),
    su=su('US', -1), su_o=su('US', -1, PO), m5=media5,
    wd_prod=d('WD', 'producao'), wd_prod_o=d('WD', 'producao', src=PO), wd_cons=d('WD', 'consumo'), wd_cons_o=d('WD', 'consumo', src=PO),
    wd_ef=d('WD', 'estoque_final'), wd_ef_o=d('WD', 'estoque_final', src=PO), wd_trade=d('WD', 'exportacao'), wd_trade_o=d('WD', 'exportacao', src=PO),
    scw=sc_w[-1], scx=sc_x[-1], scx_ant=sc_x[-2], ch_ef=d('CH', 'estoque_final'),
)
for k, v in N.items(): print(k, round(v, 2))
open('/home/claude/wasde/graficos.json', 'w').write(json.dumps(dict(g1=g1, g2=g2, g3=g3, g4=g4, g5=g5, g6=g6, g7=g7, rev=rev)))
