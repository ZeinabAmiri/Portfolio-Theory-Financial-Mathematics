"""Compute observed 1- and 3-year price CAGRs using chronological dates."""
import argparse
import pandas as pd
from common import load_prices

def calculate(data, end='2025-12-31', horizons=(1, 3)):
    end = pd.Timestamp(end)
    rows = []
    for ticker, g in data.groupby('Ticker'):
        g = g.sort_values('Date')
        ending = g[g.Date <= end]
        if ending.empty:
            continue
        last = ending.iloc[-1]
        for years in horizons:
            anchor = end - pd.DateOffset(years=years)
            prior = g[g.Date <= anchor]
            if prior.empty:
                continue
            first = prior.iloc[-1]
            ratio = float(last.Close) / float(first.Close)
            rows.append({'Ticker': ticker, 'Years': years,
                         'StartDate': first.Date.strftime('%Y-%m-%d'),
                         'EndDate': last.Date.strftime('%Y-%m-%d'),
                         'StartPrice': float(first.Close), 'EndPrice': float(last.Close),
                         'TotalReturnPct': 100*(ratio-1),
                         'AnnualizedReturnPct': 100*(ratio**(1/years)-1)})
    return pd.DataFrame(rows)

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--input', required=True)
    ap.add_argument('--end', default='2025-12-31')
    a = ap.parse_args()
    result = calculate(load_prices(a.input), end=a.end)
    if result.empty: raise SystemExit('Not enough input history')
    print(result.to_string(index=False, float_format=lambda x: f'{x:.4f}'))

if __name__ == '__main__': main()
