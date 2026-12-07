"""Optional LSEG/Refinitiv Data Library extraction; requires licensed session.

No tokens, passwords or proprietary exported data are stored in the repository.
The returned field shape can vary by data-library version/entitlements: inspect
and validate the live response before using it as official market data.
"""
import argparse
from pathlib import Path
import pandas as pd

STOCKS=['NVDA.O','PLTR.O','TSLA.O','AMZN.O','AMD.O','AAPL.O']

def wide_to_long(frame):
    if isinstance(frame.columns,pd.MultiIndex):
        if frame.columns.nlevels==2 and len(set(frame.columns.get_level_values(1)))==1:
            frame=frame.copy();frame.columns=frame.columns.get_level_values(0)
        else:
            raise ValueError('Unexpected LSEG multi-level columns; review response manually')
    df=frame.reset_index()
    if 'Date' not in df.columns:raise ValueError('Expected Date index from LSEG response')
    selected=[s for s in STOCKS if s in df.columns]
    if not selected:raise ValueError('No requested ticker columns in LSEG response')
    long=df.melt(id_vars=['Date'],value_vars=selected,var_name='Ticker',value_name='Close')
    long['Close']=pd.to_numeric(long.Close,errors='coerce')
    return long.dropna(subset=['Date','Close']).sort_values(['Ticker','Date'])

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--frequency',choices=['monthly','daily'],default='monthly')
    ap.add_argument('--output',required=True)
    ap.add_argument('--start',default='2021-01-01')
    ap.add_argument('--end',default='2025-12-31')
    a=ap.parse_args()
    try:import refinitiv.data as rd
    except ImportError as e:raise SystemExit('Install/configure licensed Refinitiv Data Library') from e
    rd.open_session()
    try:
        result=rd.get_history(universe=STOCKS,fields=['TR.PriceClose'],parameters={
            'SDate':a.start,'EDate':a.end,'Frq':'M' if a.frequency=='monthly' else 'D'})
    finally:rd.close_session()
    long=wide_to_long(result)
    out=Path(a.output);out.parent.mkdir(parents=True,exist_ok=True)
    long.to_csv(out,index=False)
    print(f'Saved {len(long)} rows to {out}; validate adjustment and entitlement metadata')

if __name__=='__main__':main()
