"""Input validation for long-format market price files."""
from pathlib import Path
import pandas as pd

def load_prices(path):
    df = pd.read_csv(Path(path), usecols=['Date', 'Ticker', 'Close'])
    df['Date'] = pd.to_datetime(df['Date'], errors='raise')
    df['Close'] = pd.to_numeric(df['Close'], errors='raise')
    if df.empty or df[['Date', 'Ticker', 'Close']].isna().any().any():
        raise ValueError('Missing date, ticker or close price')
    if (df['Close'] <= 0).any():
        raise ValueError('Close prices must be positive')
    if df.duplicated(['Ticker', 'Date']).any():
        raise ValueError('Duplicate ticker/date observations')
    return df.sort_values(['Ticker', 'Date']).reset_index(drop=True)
