"""Reproducible synthetic multi-asset market risk lab; no actual market prices."""
from pathlib import Path
import numpy as np
import csv
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'outputs'; OUT.mkdir(exist_ok=True)
rng=np.random.default_rng(2026)
# Daily risk factors: equity return, yield change in bp, credit spread change in bp.
cor=np.array([[1,.2,-.65],[.2,1,-.1],[-.65,-.1,1]])
vol=np.array([.012,6,5]); cov=cor*np.outer(vol,vol)
assert np.linalg.eigvalsh(cov).min()>0
f=rng.multivariate_normal(np.zeros(3),cov,1000)
# Prespecified synthetic stressed regime in holdout only.
f[750:810]*=2.5
exposure=np.array([400000,-270,-200]) # dollars per unit factor; rate DV01 and spread CS01
pnl=f@exposure; loss=-pnl
train=f[:500]; mc=rng.multivariate_normal(train.mean(0),np.cov(train,rowvar=False),100000)
mc_loss=-(mc@exposure)
def metrics(x,q):
    v=np.quantile(x,q); return v,x[x>=v].mean()
def save(name,header,rows):
    with (OUT/name).open('w',newline='') as fh:
        w=csv.writer(fh); w.writerow(header); w.writerows(rows)
rows=[]
for method,x in [('Synthetic empirical',loss[:500]),('Gaussian Monte Carlo',mc_loss)]:
    for q in [.95,.99]:
        v,e=metrics(x,q); rows.append([method,q,round(v,2),round(e,2)]); assert e>=v
save('portfolio_var_es.csv',['method','confidence','VaR_USD','ES_USD'],rows)
# Rolling empirical 99% VaR uses only previous 250 observations.
t=np.arange(500,1000); v=np.array([np.quantile(loss[i-250:i],.99) for i in t]); hits=loss[t]>v
save('portfolio_backtest.csv',['day','loss_USD','prior_250_day_VaR_USD','exception'],zip(t+1,loss[t],v,hits.astype(int)))
scenarios=[('Equity selloff',-.20,0,50),('Inflation shock',-.10,150,30),('Flight to quality',-.15,-100,100),('Joint adverse',-.25,200,150)]
stress=[(n,a,b,c,*((np.array([a,b,c])*exposure).tolist()),np.array([a,b,c])@exposure) for n,a,b,c in scenarios]
save('portfolio_stress.csv',['scenario','equity_return','yield_bp','spread_bp','equity_PnL','rate_PnL','credit_PnL','total_PnL'],stress)
save('portfolio_factors.csv',['day','equity_return','yield_change_bp','spread_change_bp','PnL_USD'],((i+1,*r,pnl[i]) for i,r in enumerate(f)))
fig,ax=plt.subplots(2,2,figsize=(12,8)); fig.suptitle('Synthetic market risk lab | $1m illustrative portfolio',fontsize=17)
ax[0,0].hist(mc_loss,bins=70,color='#527c9a'); vv,es=metrics(mc_loss,.99); ax[0,0].axvline(vv,color='#ba4a48',label='99% VaR'); ax[0,0].axvline(es,color='#e39442',label='99% ES'); ax[0,0].legend(); ax[0,0].set_title('Simulated daily loss ($)')
ax[0,1].plot(t+1,loss[t],lw=.7,label='Loss'); ax[0,1].plot(t+1,v,label='Rolling 99% VaR'); ax[0,1].scatter(t[hits]+1,loss[t][hits],s=12,color='red',label='Exception'); ax[0,1].legend(fontsize=8); ax[0,1].set_title('Out-of-sample synthetic backtest')
ax[1,0].barh([s[0] for s in stress],[s[-1] for s in stress],color='#ba4a48'); ax[1,0].set_title('Hypothetical stress P&L ($)')
c=np.corrcoef(train,rowvar=False); im=ax[1,1].imshow(c,vmin=-1,vmax=1,cmap='coolwarm'); names=['Equity','Yield','Spread']; ax[1,1].set_xticks(range(3),names); ax[1,1].set_yticks(range(3),names); ax[1,1].set_title('Training factor correlations');
for i in range(3):
    for j in range(3): ax[1,1].text(j,i,f'{c[i,j]:.2f}',ha='center',va='center')
fig.tight_layout(); fig.savefig(OUT/'portfolio_dashboard.png',dpi=150); plt.close(fig)
print(rows); print('Exceptions',hits.sum(),'of',len(t),'stress',stress)
