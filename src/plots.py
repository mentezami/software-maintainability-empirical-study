import pandas as pd,numpy as np,matplotlib.pyplot as plt
plt.rcParams.update({'font.size':9,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.edgecolor':'#8394a5','text.color':'#18324a','ytick.color':'#18324a','xtick.color':'#18324a'})
d=pd.read_csv('endpoints.csv').sort_values('delta')
u=pd.read_csv('token_hash.csv').sort_values('diff')
for a,keys,names,file,lab,x in [(d,['delta','weighted_delta'],['Median','Line-weighted mean'],'evolution','Change in score from first to last release',0),(u,['size','mi'],['Line count','Composite score'],'ranking','Mean within-library AUC',.5)]:
 fig,ax=plt.subplots(figsize=(7.1,4.9));y=np.arange(len(a))
 ax.axvline(x,c='#8b999f',lw=.8,ls='--');ax.grid(axis='x',color='#e2eaee')
 ax.hlines(y,a[keys[0]],a[keys[1]],color='#90a2ae',lw=1.5)
 for k,c,m,n in zip(keys,['#126480','#cc581e'],['o','x'],names):ax.scatter(a[k],y,marker=m,s=28,c=c,label=n,zorder=3)
 ax.set_yticks(y,a.project);ax.tick_params(axis='y',length=0);ax.legend(loc='lower center',bbox_to_anchor=(.5,1),ncol=2,frameon=False);ax.set_xlabel(lab)
 fig.tight_layout(pad=.4);fig.savefig(file+'.png',dpi=280)
