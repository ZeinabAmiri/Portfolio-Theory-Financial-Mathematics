import sys
import math
import unittest
from pathlib import Path
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from common import load_prices
from task1_annualized_returns import calculate as annualized
from task2_compounding import calculate as compounding
from task3_future_value import rate_equivalents, value_at_years
from task4_var_es import tail_metrics,calculate as var_es

class FinanceMathTests(unittest.TestCase):
    def test_synthetic_schema(self):
        for name in ('synthetic_monthly_prices.csv','synthetic_daily_prices.csv'):
            df=load_prices(ROOT/'data'/name)
            self.assertEqual(df.Ticker.nunique(),6)
            self.assertTrue((df.Close>0).all())
    def test_task1_exact_annualization(self):
        dates=['2022-12-31','2023-12-31','2024-12-31','2025-12-31']
        df=pd.DataFrame({'Date':pd.to_datetime(dates),'Ticker':['X']*4,'Close':[100,110,121,133.1]})
        r=annualized(df,end='2025-12-31')
        self.assertAlmostEqual(r.loc[r.Years==3,'AnnualizedReturnPct'].iloc[0],10,places=9)
        self.assertAlmostEqual(r.loc[r.Years==1,'AnnualizedReturnPct'].iloc[0],10,places=9)
    def test_task2_fixed_rate_conventions(self):
        rows=compounding(.058,.058)
        self.assertAlmostEqual(rows[0]['PeriodRateEARFixed'],.058)
        self.assertAlmostEqual(rows[0]['EffectiveEARFromAPR'],.058)
        self.assertTrue(rows[-1]['NominalAPRFromEAR']<.058)
    def test_task3_equivalent_future_value(self):
        ear,apr,rcc=rate_equivalents(100,121,2)
        self.assertAlmostEqual(ear,.1)
        self.assertAlmostEqual(rcc,math.log(1.1))
        values=value_at_years(1000,7,ear,apr,rcc)
        self.assertTrue(max(values)-min(values)<1e-8)
    def test_task4_empirical_tail_loss(self):
        returns=[-.10,-.04,-.01,.01,.03,.05,.06,.02,.02,.02]
        v=tail_metrics(returns,alpha=.1)
        self.assertGreater(v['EmpiricalVaR_Loss'],0)
        self.assertAlmostEqual(v['EmpiricalES_Loss'],.10)
        self.assertGreater(v['NormalES_Loss'],v['NormalVaR_Loss'])
    def test_task4_returns_by_ticker(self):
        df=load_prices(ROOT/'data/synthetic_daily_prices.csv')
        self.assertEqual(len(var_es(df)),6)
    def test_reject_duplicate_observation(self):
        df=load_prices(ROOT/'data/synthetic_monthly_prices.csv')
        duplicate=pd.concat([df,df.iloc[[0]]],ignore_index=True)
        path=ROOT/'data'/'_temp_duplicates.csv'
        try:
            duplicate.to_csv(path,index=False)
            with self.assertRaises(ValueError):load_prices(path)
        finally:path.unlink(missing_ok=True)
    def test_normal_tail_expected_shortfall_formula(self):
        from scipy.stats import norm
        v=tail_metrics(np.linspace(-.1,.1,101),alpha=.05)
        z=norm.ppf(.05)
        self.assertAlmostEqual(v['NormalES_Loss'],v['StdReturn']*norm.pdf(z)/.05,places=10)

if __name__=='__main__': unittest.main()
