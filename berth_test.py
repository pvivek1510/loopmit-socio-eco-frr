"""Independent replications of a deterministic-arrival, parallel-server queue."""
from pathlib import Path
from heapq import heapreplace
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
root=Path(__file__).resolve().parent
required=352e7*(.08/(1-1.08**-30)+.015)/(4.4-.042*7)
peak=1.5*required/(365*18*2)
interval=3600*40*.8/peak
arrivals=np.arange(0,10800,interval)
def wait95(count,dwell):
    free=[0.]*count
    waits=[]
    for t,service in zip(arrivals,dwell):
        start=max(t,free[0])
        heapreplace(free,start+service)
        if t>=3600:
            waits.append(start-t)
    return np.percentile(waits,95)
assert wait95(11,np.full(len(arrivals),120.))==0
rng=np.random.default_rng(2026)
rows=[]
for rep in range(200):
    dwell=rng.gamma(4,30,len(arrivals))
    rows.append([wait95(k,dwell) for k in [10,11,12,13,14]])
df=pd.DataFrame(rows,columns=[10,11,12,13,14])
df.to_csv(root/'berth_replications.csv',index_label='replicate')
mean=df.mean()
ci=1.96*df.sem()
print(interval,peak,mean,ci)
fig,axes=plt.subplots(1,2,figsize=(6,2.85),layout='constrained')
for ax,idx,title in zip(axes,[[10],[11,12,13,14]],['Overloaded','Below full utilisation']):
    ax.bar(idx,mean[idx],yerr=ci[idx],capsize=4,color='#b34d27' if len(idx)==1 else '#176275',width=.55)
    ax.set_xticks(idx)
    ax.set_title(title,fontsize=13)
    ax.set_ylim(0,mean[idx].max()*1.35)
    for k in idx:ax.text(k,mean[k]+ci[k]+.025*mean[idx].max(),f'{mean[k]:.1f}',ha='center',fontsize=12)
    ax.spines[['top','right']].set_visible(False)
axes[0].set_ylabel('Wait (seconds)')
fig.supxlabel('Boarding berths per direction')
fig.savefig(root/'figures/simulated_wait.pdf')
