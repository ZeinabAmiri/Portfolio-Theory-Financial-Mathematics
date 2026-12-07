"""Value growth with consistently equivalent EAR, nominal APR12 and Rcc."""
import argparse
import math
from pathlib import Path
import pandas as pd
from common import load_prices

def rate_equivalents(p0, p1, years):
    if p0 <= 0 or p1 <= 0 or years <= 0: raise ValueError('Invalid prices/horizon')
    ear=(p1/p0)**(1/years)-1
    nominal_apr_monthly=12*((1+ear)**(1/12)-1)
    continuously_compounded=math.log1p(ear)
    return ear,nominal_apr_monthly,continuously_compounded

def value_at_years(principal, t, ear, apr12, rcc):
    return (principal*(1+ear)**t,
            principal*(1+apr12/12)**(12*t),
            principal*math.exp(rcc*t))

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--input',required=True)
    ap.add_argument('--output-dir',default='outputs')
    ap.add_argument('--principal',type=float,default=1000)
    args=ap.parse_args()
    if args.principal<=0: raise ValueError('Principal must be positive')
    df=load_prices(args.input);rows=[];curves=[]
    for ticker,g in df.groupby('Ticker'):
        if len(g)<2:continue
        p0,p1=float(g.Close.iloc[0]),float(g.Close.iloc[-1])
        actual_years=(g.Date.iloc[-1]-g.Date.iloc[0]).days/365.25
        ear,apr,rcc=rate_equivalents(p0,p1,actual_years)
        rows.append({'Ticker':ticker,'EAR_CAGR':ear,'EquivalentNominalAPR12':apr,'EquivalentRcc':rcc})
        for yr in range(11):
            a,b,c=value_at_years(args.principal,yr,ear,apr,rcc)
            curves.append({'Ticker':ticker,'Year':yr,'EAR_value':a,'APR12_value':b,'Rcc_value':c})
    out=Path(args.output_dir);out.mkdir(parents=True,exist_ok=True)
    pd.DataFrame(rows).to_csv(out/'annual_rate_equivalents.csv',index=False)
    pd.DataFrame(curves).to_csv(out/'future_value_equivalent_methods.csv',index=False)
    print(pd.DataFrame(rows).to_string(index=False))
    print('All equivalent future-value methods coincide by construction.')

if __name__=='__main__':main()
