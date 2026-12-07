"""Estimate lower-tail 95% empirical and Normal VaR/ES on daily price returns."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import norm
from common import load_prices

def tail_metrics(returns, alpha=0.05):
    x=np.asarray(returns,dtype=float)
    x=x[np.isfinite(x)]
    if not 0<alpha<1 or len(x)<3: raise ValueError('Need >=3 returns and 0<alpha<1')
    mu=float(np.mean(x));sd=float(np.std(x,ddof=1))
    quantile=float(np.quantile(x,alpha))
    z=float(norm.ppf(alpha))
    return {'EmpiricalVaR_Loss':-quantile,
            'EmpiricalES_Loss':-float(np.mean(x[x<=quantile])),
            'NormalVaR_Loss':-(mu+sd*z),
            'NormalES_Loss':-mu+sd*float(norm.pdf(z))/alpha,
            'MeanReturn':mu,'StdReturn':sd,'Count':len(x)}

def calculate(df,alpha=.05):
    rows=[]
    for ticker,g in df.groupby('Ticker'):
        r=g.sort_values('Date').Close.pct_change().dropna()
        if len(r)<3:continue
        rows.append({'Ticker':ticker,**tail_metrics(r,alpha=alpha)})
    return pd.DataFrame(rows)

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--input',required=True)
    ap.add_argument('--output-dir',default='outputs')
    ap.add_argument('--alpha',type=float,default=.05)
    a=ap.parse_args()
    result=calculate(load_prices(a.input),a.alpha)
    if result.empty:raise SystemExit('Need at least four daily prices per ticker')
    out=Path(a.output_dir);out.mkdir(parents=True,exist_ok=True)
    result.to_csv(out/'var_es_by_stock.csv',index=False)
    print(result.to_string(index=False,float_format=lambda x:f'{x:.5f}'))
    print('Positive numbers denote daily losses as fractions; multiply by 100 for %.')

if __name__=='__main__':main()
