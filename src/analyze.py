import numpy as np,pandas as pd,json
from scipy.stats import rankdata
rng=np.random.default_rng(20261218)
f=pd.read_csv('files.csv',dtype={'version':str})
r=pd.DataFrame([a for g in json.load(open('retrieval.json')) if len(g)==5 for a in g]).sort_values(['project','date','version'])
assert not f.duplicated(['project','version','path']).any()
print('files, errors, unique',len(f),f.error.sum(),f.digest.nunique())
f=f[f.error==0]
def auc(y,s):
 n=y.sum();m=len(y)-n
 if n*m==0:return np.nan
 return (rankdata(s)[y].sum()-n*(n+1)/2)/(n*m)
L=[];T=[];A=[]
for p,b in r.groupby('project'):
 prev=None
 for i,row in enumerate(b.itertuples()):
  a=f[(f.project==p)&(f.version==row.version)].set_index('path')
  assert len(a)
  L.append(dict(project=p,version=row.version,date=row.date,stars=row.stars,forks=row.forks,files=len(a),sloc=a['loc'].sum(),median=a.mi.median(),mean=a.mi.mean(),weighted=np.average(a.mi,weights=a['loc']),p10=a.mi.quantile(.1)))
  if i==0:first=a
  if i==4:
   ids=a.index.intersection(first.index)
   A.append(dict(project=p,common=len(ids),initial=len(first),final=len(a),delta=a.mi.median()-first.mi.median(),mean_delta=a.mi.mean()-first.mi.mean(),weighted_delta=L[-1]['weighted']-L[-5]['weighted'],fixed=a.loc[ids].mi.median()-first.loc[ids].mi.median()))
  if i:
   ids=a.index.intersection(prev.index);q=prev.loc[ids];z=a.loc[ids]
   for kind in ['token_hash','digest']:
    y=(q[kind]!=z[kind]).to_numpy()
    T.append(dict(project=p,source=ver,target=row.version,kind=kind,n=len(q),changed=y.sum(),mi=auc(y,-q.mi),size=auc(y,q['loc']),cc=auc(y,q.complexity)))
  prev=a;ver=row.version
l,t,d=map(pd.DataFrame,[L,T,A])
for name,x in [('releases',l),('transitions',t),('endpoints',d)]:x.to_csv(name+'.csv',index=False)
print(l.date.min(),l.date.max(),len(l),l.files.min(),l.files.max())
print(d.round(2).to_string(index=False))
def report(x,func=np.mean):
 x=np.asarray(x);return np.round([func(x),*np.percentile(func(rng.choice(x,(10000,len(x))),axis=1),[2.5,97.5])],5)
for k in ['delta','mean_delta','weighted_delta','fixed']:
 print(k,report(d[k].dropna(),np.median),sum(d[k]<0),sum(d[k]>0),sum(d[k]*d.delta<0))
for kind,g in t.groupby('kind'):
 print(kind,len(g),g.n.sum(),g.changed.sum(),len(g.dropna()),g.dropna().n.sum())
 u=g.dropna().groupby('project')[['mi','size','cc']].mean()
 u['diff']=u.mi-u['size'];u.to_csv(kind+'.csv')
 print(len(u),sum(u['diff']>0),*[report(u[k]) for k in u])
 print('final only',g.groupby('project').tail(1)[['mi','size','cc']].mean().values)
 print('min20',g[(g.changed>=5)&(g.n-g.changed>=5)&(g.n>=20)].groupby('project')[['mi','size','cc']].mean().mean().values)
e=l.groupby('project').tail(1).dropna()
def rho(x,y):
 a,b=[rankdata(z,axis=-1) for z in [x,y]]
 a-=a.mean(axis=-1,keepdims=True);b-=b.mean(axis=-1,keepdims=True)
 return (a*b).sum(axis=-1)/np.sqrt((a*a).sum(axis=-1)*(b*b).sum(axis=-1))
print('e',len(e),e.stars.min(),e.stars.max(),e.date.min())
for v in ['stars','forks']:
 x=e[v].to_numpy();y=e['median'].to_numpy()
 idx=rng.integers(len(e),size=(10000,len(e)));obs=rho(x,y)
 print(v,obs,np.percentile(rho(x[idx],y[idx]),[2.5,97.5]),(1+sum(abs(rho(x,rng.permuted(np.tile(y,(49999,1)),axis=1)))>=abs(obs)-1e-12))/50000,rho(x,e['mean']),rho(x,e.weighted),rho(x,e.sloc))
print('declines',sum((a['median'].diff().dropna()<0).all() for _,a in l.groupby('project')))
from scipy.stats import rankdata
def partial(a,b,c):
 X=np.column_stack([np.ones(len(a)),rankdata(c)])
 def residual(y):
  z=rankdata(y);return z-X@np.linalg.lstsq(X,z,rcond=None)[0]
 return np.corrcoef(residual(a),residual(b))[0,1]
for v in ['stars','forks']:
 print(v,'partial size',partial(e[v],e['median'],e.sloc),'recent',rho(e[e.date>='2024'][v],e[e.date>='2024']['median']))
print('size correlation',rho(-f.mi,f['loc']))
print('reversals >=1 both',d[(abs(d.delta)>=1)&(abs(d.weighted_delta)>=1)&(d.delta*d.weighted_delta<0)].project.tolist())
print('time spans',l.groupby('project').date.apply(lambda x:(pd.to_datetime(x.max())-pd.to_datetime(x.min())).days).describe())
for kind,g in t.groupby('kind'):
 for key,a in [('final',g.groupby('project').tail(1)),('min20',g[(g.changed>=5)&(g.n-g.changed>=5)&(g.n>=20)])]:
  z=a.dropna().groupby('project')[['mi','size']].mean()
  print(kind,key,len(a.dropna()),len(z),report(z.mi-z['size']))
print('no variation',t[(t.kind=='token_hash')&t.mi.isna()][['project','n','changed']])
print('latest',e[['project','median','stars']].to_string(index=False))
# Extra checks on size, clipping and review effort
extra=[]
for p,b in r.groupby('project'):
 for i,row in enumerate(b.itertuples()):
  a=f[(f.project==p)&(f.version==row.version)].set_index('path')
  if i:
   ids=a.index.intersection(prev.index);q=prev.loc[ids];z=a.loc[ids]
   y=(q.token_hash!=z.token_hash).to_numpy()
   if 0<sum(y)<len(y):
    k=int(np.ceil(.2*len(y)))
    def top(s):
     s=np.asarray(s);cut=sorted(s)[-k];w=(s>cut).astype(float);w[s==cut]=(k-w.sum())/(s==cut).sum()
     return w[y].sum()/sum(y)
    win=cnt=0
    for _,sub in q.assign(changed=y).groupby('loc'):
     yy=sub.changed.to_numpy();n=sum(yy)*(len(yy)-sum(yy))
     if n:win+=n*auc(yy,-sub.mi);cnt+=n
    extra.append(dict(project=p,version=ver,clip=auc(y,-np.maximum(0,q.mi)),raw=auc(y,-q.mi),size=auc(y,q['loc']),mi_recall=top(-q.mi),size_recall=top(q['loc']),wins=win,pairs=cnt))
  prev=a;ver=row.version
h=pd.DataFrame(extra);h.to_csv('checks.csv',index=False)
v=h.groupby('project').mean(numeric_only=True)
print('recall',v.mi_recall.mean(),v.size_recall.mean(),report(v.mi_recall-v.size_recall),'clip',v['clip'].mean(), report(v['clip']-v['size']))
w=h.groupby('project')[['wins','pairs']].sum();w=w[w.pairs>0]
print('within',len(w),h.pairs.sum(),(h.pairs>0).sum(),report(w.wins/w.pairs),h.wins.sum()/h.pairs.sum(),(f.mi<0).sum())
