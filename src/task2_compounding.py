"""Compare rates when annual effective or nominal APR are held constant."""
import argparse
import math

PERIODS = [('1 year', 1), ('6 months', 1/2), ('1 quarter', 1/4),
           ('1 month', 1/12), ('1 week', 1/52), ('1 day', 1/365)]

def calculate(ear=0.058, apr=0.058):
    if ear <= -1 or apr <= -1: raise ValueError('Rates outside valid range')
    result=[]
    for label, t in PERIODS:
        period_from_ear = (1+ear)**t-1
        period_from_apr = apr*t
        if 1+period_from_apr <= 0: raise ValueError('Period growth must be positive')
        result.append({'Period':label,'T':t,'PeriodRateEARFixed':period_from_ear,
                       'NominalAPRFromEAR':period_from_ear/t,
                       'PeriodRateAPRFixed':period_from_apr,
                       'EffectiveEARFromAPR':(1+period_from_apr)**(1/t)-1})
    return result

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--ear',type=float,default=.058)
    ap.add_argument('--apr',type=float,default=.058)
    a=ap.parse_args()
    for row in calculate(a.ear,a.apr):
        print(' | '.join(f'{k}={v:.6f}' if isinstance(v,float) else f'{k}={v}' for k,v in row.items()))
    print(f'Continuous equivalent of EAR: {math.log1p(a.ear):.6f}')
    print(f'EAR implied by continuous rate {a.apr:.4f}: {math.expm1(a.apr):.6f}')

if __name__ == '__main__':main()
