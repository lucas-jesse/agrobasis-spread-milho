import json, numpy as np, pandas as pd
d=json.load(open('/home/claude/agrobasis-spread-milho/dados/interculturas.json'))
S=pd.DataFrame({k:d['serie'][k] for k in ['zs','zc']},index=pd.to_datetime(d['serie']['datas']))
S['sm']=S.zs/S.zc
H=126
S['f_sm']=S.sm.shift(-H)/S.sm-1; S['f_zs']=S.zs.shift(-H)/S.zs-1; S['f_zc']=S.zc.shift(-H)/S.zc-1
S['f_sm252']=S.sm.shift(-252)-S.sm
for lo,hi in [(0,2.2),(2.2,2.5),(2.5,2.8),(2.8,9)]:
    x=S[(S.sm>=lo)&(S.sm<hi)].dropna()
    print(lo,hi,len(x),'ratio6m %.1f%%'%(x.f_sm.mean()*100),'fell %.0f%%'%((x.f_sm<0).mean()*100),'soja %.1f%% milho %.1f%%'%(x.f_zs.mean()*100,x.f_zc.mean()*100),'abs ratio chg12m %.2f'%x.f_sm252.mean())
# episodes: first day crossing 2.8 after 60 days below
ep=[];last=None
above=S.sm>=2.8
for t,v in above.items():
    if v and (last is None or (t-last).days>180): ep.append(t)
    if v: last=t
for t in ep:
    i=S.index.get_loc(t); r=S.iloc[i]
    j=min(i+H,len(S)-1); k=min(i+252,len(S)-1)
    pk=S.sm.iloc[i:i+120].max(); pkd=S.sm.iloc[i:i+120].idxmax()
    print(t.date(), round(r.sm,2),'pico',round(pk,2),pkd.date(),'6m',round(S.sm.iloc[j],2),'12m',round(S.sm.iloc[k],2), 'zs',r.zs,'->',S.zs.iloc[j],'zc',r.zc,'->',S.zc.iloc[j])
# recent trajectory
for dt in ['2025-12-18','2026-06-30','2026-08-31','2026-09-30','2026-10-30','2026-11-30','2026-12-18']:
    r=S.loc[:dt].iloc[-1]; print(dt, r.zs, r.zc, round(r.sm,3))
print('max since 2011', S.sm.idxmax().date(), S.sm.max().round(3))
print('days >=2.876', (S.sm>=2.876).mean())
# last time above current
print('last time >= now before Dec26', S[(S.sm>=2.87)&(S.index<'2026-11-01')].index[-1].date())
