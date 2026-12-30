import pandas as pd,numpy as np,matplotlib.pyplot as plt
from itertools import product
from pathlib import Path
import os
os.chdir(Path(__file__).resolve().parent)
d=pd.read_csv('corridor_distances.csv',index_col=0).km
a=pd.read_csv('evidence_scoring_sheet.csv',index_col=0).loc[d.index]
x=pd.DataFrame(dict(D=a.iloc[:,1],N=a.iloc[:,8],M=a.iloc[:,7],km=d))
ref=x.max()
def indicators(b=x,L=1.15,e=42,delay=0,annual=False):
    km=b.km
    f=b[['D','N','M']]/ref[['D','N','M']]
    f['T']=(52+km*(60/650-60*L/700)-delay)/(155+60*km/650)
    f['G']=km/ref.km*(1-L*e*.710/159.42)
    if annual:f.G*=b.D/ref.D
    return f
def pillars(f):
    return pd.DataFrame(dict(Economic=(22*f.D+8*f.N)/30,Social=(2*f['T']+f.M)/3,Environmental=f.G))*100
def total(f):return pillars(f)@[.48,.4,.12]
def rank(y):return y.round(9).rank(ascending=False,method='min').astype(int)
f=indicators()
r=pillars(f)
r['Baseline']=total(f)
r['BaselineRank']=rank(r.Baseline)
r=r.sort_values('BaselineRank')
idx=r.index
r.join(f).to_csv('corridor_ratings.csv')
def tex(name,rows):
    with open(name,'w') as h:
        for row in rows:print(' & '.join(str(z).replace('–','--') for z in row)+r' \\',file=h)
        if name in {'comparison_rows.tex', 'omit_rows.tex'}:
            print(r'\bottomrule', file=h)
tex('rank_rows.tex',[[i+1,n,*[f'{v:.2f}' for v in r.loc[n].iloc[:4]]] for i,n in enumerate(idx)])
alt=pd.DataFrame({'Base':r.BaselineRank})
for key in ['D','N','M','T','G','DM','proportion']:
    z=f.copy()
    if key=='proportion':z.G=1-1.15*42*.71/159.42
    elif key=='DM':
        for c in key:z[c]=np.log1p(x[c]/x[c].median())/np.log1p(ref[c]/x[c].median())
    else:z[key]=0
    alt[key]=rank(total(z))
alt['equal']=rank(r.iloc[:,:3].mean(axis=1))
alt['green']=rank(r.iloc[:,:3]@[.24,.2,.56])
alt.to_csv('alternatives.csv')
f.corr().to_csv('overlap.csv')
for step in [50,100,200]:
    W=np.array([(i,j,step-i-j) for i in range(step+1) for j in range(step-i+1)])
    A=(W@r.iloc[:,:3].values.T/step).round(9)
    R=1+(A[:,:,None]>A[:,None,:]).sum(1)
    stats=pd.DataFrame(dict(first=(R==1).mean(0)*100,top3=(R<=3).mean(0)*100,worst=R.max(0)),index=idx)
    stats.to_csv(f'grid{step}.csv')
    if step==100:
        ax=stats[['top3','first']].plot.barh(figsize=(6,6),color=['#93c9bf','#145773'],width=.86)
        ax.invert_yaxis();ax.set(xlabel='Share of weight combinations (%)',ylabel='',xlim=(0,100))
        ax.legend(['Top three','First'],loc='lower right')
        plt.tight_layout();plt.savefig('figures/priority.pdf')
runs=[]
for L,e,h,annual in product([1.05,1.15,1.30],[42,196],[0,50],[True,False]):
    y=total(indicators(x,L,e,h*d.index.isin(['Bengaluru–Hyderabad','Ahmedabad–Delhi']),annual))
    runs.append(pd.DataFrame(dict(alignment=L,energy=e,delay=h,annual=annual,score=y,position=rank(y))))
u=pd.concat(runs);u.to_csv('input_sensitivity_runs.csv')
summary=pd.DataFrame(index=idx)
fig,ax=plt.subplots(figsize=(7,6),layout='constrained')
for annual,k,color,offset in [(True,'annual','#be572f',-.14),(False,'trip','#126375',.14)]:
    block=u[u.annual==annual].groupby(level=0).position
    summary[k]=rank(total(indicators(annual=annual)))
    summary[k+'Range']=block.min().astype(str)+'--'+block.max().astype(str)
    y=np.arange(18)+offset
    ax.hlines(y,block.min()[idx],block.max()[idx],color=color,lw=2)
    ax.scatter(summary[k],y,label=k,color=color)
ax.set(yticks=range(18),yticklabels=idx,xticks=range(1,19),xlabel='Rank in 12 scenarios per emissions measure')
ax.invert_yaxis();ax.legend()
fig.savefig('figures/input_sensitivity.pdf')
summary.to_csv('input_sensitivity_summary.csv')
tex('stress.tex',[[n,*summary.loc[n]] for n in idx])
q=.48*r.Economic+.30*r.Social+.07*r.Environmental
gap=q.iloc[0]-q
pd.DataFrame(dict(known=q,rail=gap/.1,terrain=gap/.05)).to_csv('missing_criteria_thresholds.csv')
frame=pd.read_csv('candidate_universe_audit.csv').dropna(subset=['annual_air_both_directions'])
links=pd.read_csv('endpoint_source_audit.csv',index_col=0).recounted_city_links
def degree(city):return links[city.str.upper().replace('THIRUVANANTHAPURAM','TRIVANDRUM')].values
b=pd.DataFrame(dict(D=frame.annual_air_both_directions,N=(degree(frame.city_a)+degree(frame.city_b))/2,M=np.sqrt(frame.population_a_2011*frame.population_b_2011),km=frame.great_circle_km))
b.index=frame.city_a+'–'+frame.city_b
pools=pd.DataFrame({gate:rank(total(indicators(b[b.D>=gate]))) for gate in [0,390000,400000,1000000]})
pools.to_csv('pool_ranks.csv')
print(pools.loc[idx[:5]])
fig,ax=plt.subplots(figsize=(6,3.2),layout='constrained')
for name in idx[:4]:ax.plot(range(4),pools.loc[name],marker='o',label=name)
ax.set(xticks=range(4),xticklabels=['All listed','390,000','400,000','1 million'],ylabel='Rank',xlabel='Minimum annual air journeys')
ax.invert_yaxis();ax.legend(ncol=2,fontsize=9,loc='lower center',bbox_to_anchor=(.5,1))
fig.savefig('figures/selection.pdf')
tests=pd.DataFrame({h:total(indicators(delay=h*(d.index=='Bengaluru–Hyderabad'))) for h in [0,1,5]})
tests.to_csv('access_switch.csv')
tex('comparison_rows.tex',[[i+1,n,*['--' if pd.isna(t) else int(t) for t in pools.loc[n,[390000,0,1000000]]],rank(tests[1])[n],rank(tests[5])[n]] for i,n in enumerate(idx)])
print(tests.loc[idx[:3]])
print(r.head(3).to_string())
# Independent substitution of physical inputs and actual savings in kg.
direct=35.2*x.D/ref.D+12.8*x.N/ref.N+40/3*x.M/ref.M+80/3*a.iloc[:,4]/a.iloc[:,2]+12*a.iloc[:,9]*1e9/(.3*x.D*778*159.42)
assert np.allclose(direct[idx],r.Baseline,atol=1e-5,rtol=0)
tex('omit_rows.tex',alt.iloc[:,:6].reset_index().values.tolist())
