import json, numpy as np, pandas as pd
R='/home/claude/agrobasis-spread-milho/dados/'
d=json.load(open(R+'interculturas.json'))
S=pd.DataFrame({k:d['serie'][k] for k in ['zs','zc','zw']},index=pd.to_datetime(d['serie']['datas']))
S['sm']=S.zs/S.zc
print('serie',S.index[0].date(),S.index[-1].date())
# annual stats of continuous ratio
y=S.sm.groupby(S.index.year).agg(['mean','min','max']); print(y.round(3))
print('full median',S.sm.median().round(3),'pct now',(S.sm<S.sm.iloc[-1]).mean().round(3), 'mean',S.sm.mean().round(3))
for q in [.1,.25,.5,.75,.9]: print(q, S.sm.quantile(q).round(3))
print('prices now', S.iloc[-1].round(2).to_dict())
# price pct since 2011
for c in ['zs','zc']: print(c,'pct',(S[c]<S[c].iloc[-1]).mean().round(2))
# new crop Feb average
sf=d['safra']['sm']
feb={}
for a,pts in sf.items():
    v=[p[1] for p in pts if 31<=p[0]<=59]
    if v: feb[int(a)]=np.mean(v)
print('feb avg newcrop',{k:round(v,3) for k,v in feb.items()})
# same date (day -14 relative i.e. Dec 18 of prior year)
x0=sf['2027'][-1][0]
same={int(a):min(pts,key=lambda p:abs(p[0]-x0))[1] for a,pts in sf.items() if a!='2027'}
print('x0',x0,same)
# PSD
anos=None;P={}
for c in ['soja','milho']:
    j=json.load(open(R+f'usda/{c}.json')); anos=j['anos']
    for p in ['US','WD','BR']:
        P[(c,p)]=pd.DataFrame(j['produtos']['grao']['paises'][p]['dados'],index=anos)
us_s,us_c=P[('soja','US')],P[('milho','US')]
su_s=us_s.estoque_final/(us_s.consumo+us_s.exportacao); su_c=us_c.estoque_final/(us_c.consumo+us_c.exportacao)
T=pd.DataFrame({'area_s':us_s.area,'area_c':us_c.area,'su_s':su_s*100,'su_c':su_c*100})
T['share_s']=T.area_s/(T.area_s+T.area_c)*100
T['d_area_s']=T.area_s.diff(); T['d_area_c']=T.area_c.diff()
# marketing-year avg ratio (Sep-Aug) for continuous
my=S.sm.groupby([(S.index - pd.offsets.DateOffset(months=8)).year]).mean()
T['ratio_my']=my
T['feb_newcrop']=pd.Series(feb)
print(T.round(2).loc[2010:])
t=T.loc[2011:2025].dropna(subset=['ratio_my'])
t['rel_su']=t.su_s/t.su_c
print('corr ratio_my vs rel_su', np.corrcoef(t.ratio_my,t.rel_su)[0,1].round(2))
print('corr ratio_my vs su_c', np.corrcoef(t.ratio_my,t.su_c)[0,1].round(2), 'vs su_s', np.corrcoef(t.ratio_my,t.su_s)[0,1].round(2))
u=T.loc[2016:2026].dropna(subset=['feb_newcrop'])
print(u[['feb_newcrop','d_area_s','d_area_c','share_s']])
print('corr feb vs d_area_s-d_area_c', np.corrcoef(u.feb_newcrop,u.d_area_s-u.d_area_c)[0,1].round(2))
print('corr feb vs share change', np.corrcoef(u.feb_newcrop,u.share_s.diff().fillna(0))[0,1].round(2))
for p in ['WD','BR']:
    a,b=P[('soja',p)],P[('milho',p)]
    print(p,'SU soja',(a.estoque_final/a.consumo*100).round(1).loc[2012:].to_dict())
    print(p,'SU milho',(b.estoque_final/b.consumo*100).round(1).loc[2008:].to_dict())
json.dump({'T':T.round(4).reset_index().to_dict('list'),'feb':feb,'same':same},open('calc.json','w'),default=float)
