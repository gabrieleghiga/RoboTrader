import pandas as pd
import numpy as np
from ib_insync import Stock, util
from config import MIN_PRICE, MIN_ATR_DOLLAR, ATR_PERIOD, MIN_RVOL

WATCHLIST = [
    'AAPL','MSFT','NVDA','TSLA','AMD','META','GOOGL',
    'AMZN','JPM','BAC','SPY','QQQ','IWM','NFLX','UBER',
    'COIN','PLTR','SOFI','XLF','XLE'
]

class StockScanner:
    def __init__(self, ib, watchlist=None):
        self.ib = ib
        self.watchlist = watchlist or WATCHLIST

    def qualify_contract(self, symbol):
        c = Stock(symbol, 'SMART', 'USD')
        self.ib.qualifyContracts(c)
        return c

    def get_bars(self, contract):
        bars = self.ib.reqHistoricalData(
            contract, endDateTime='', durationStr='30 D',
            barSizeSetting='1 day', whatToShow='TRADES', useRTH=True)
        return util.df(bars).set_index('date') if bars else None

    def compute_atr(self, df):
        h,l,c = df['high'],df['low'],df['close']
        pc    = c.shift(1)
        tr    = pd.concat([h-l,(h-pc).abs(),(l-pc).abs()],axis=1).max(axis=1)
        return tr.rolling(ATR_PERIOD).mean().iloc[-1]

    def compute_rvol(self, df):
        avg = df['volume'].iloc[-21:-1].mean()
        return df['volume'].iloc[-1] / avg if avg > 0 else 0

    def compute_tick_size(self, price):
        if price < 20:   return 0.01
        elif price < 100: return 0.02
        elif price < 500: return 0.05
        return 0.10

    def scan(self):
        qualified = []
        for symbol in self.watchlist:
            try:
                contract = self.qualify_contract(symbol)
                df = self.get_bars(contract)
                if df is None or len(df) < ATR_PERIOD+5: continue
                price = df['close'].iloc[-1]
                if price < MIN_PRICE: continue
                atr  = self.compute_atr(df)
                if atr < MIN_ATR_DOLLAR: continue
                rvol = self.compute_rvol(df)
                if rvol < MIN_RVOL: continue
                tick_size = self.compute_tick_size(price)
                qualified.append({
                    'symbol':symbol,'contract':contract,
                    'price':round(price,2),'atr':round(atr,3),
                    'atr_pct':round(atr/price*100,2),'rvol':round(rvol,2),
                    'tick_size':tick_size,'score':round(atr/price*100*rvol,3)})
            except Exception as e:
                print(f'Scanner error {symbol}: {e}')
        return sorted(qualified, key=lambda x: x['score'], reverse=True)
