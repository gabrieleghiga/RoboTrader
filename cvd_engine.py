import numpy as np
from collections import deque
from datetime import datetime

class CVDEngine:
    def __init__(self, lookback=200):
        self.lookback     = lookback
        self.trades       = deque(maxlen=lookback)
        self.bid          = None
        self.ask          = None
        self.cvd_values   = deque(maxlen=lookback)
        self.cvd_current  = 0.0
        self.price_highs  = deque(maxlen=20)
        self.price_lows   = deque(maxlen=20)
        self.cvd_at_highs = deque(maxlen=20)
        self.cvd_at_lows  = deque(maxlen=20)
        self._last_price  = None
        self._last_class  = None

    def on_quote(self, bid, ask):
        self.bid = bid; self.ask = ask

    def on_trade(self, price, volume, ts=None):
        if price is None or volume is None: return
        delta = self._classify(price, volume)
        self.cvd_current += delta
        self.trades.append({'price':price,'volume':volume,'delta':delta,'cvd':self.cvd_current})
        self.cvd_values.append(self.cvd_current)
        self._update_swing_points(price)
        self._last_price = price

    def _classify(self, price, volume):
        if self.bid is not None and self.ask is not None:
            mid = (self.bid + self.ask) / 2
            if price > mid:   self._last_class = +1; return +volume
            elif price < mid: self._last_class = -1; return -volume
        if self._last_price is not None:
            if price > self._last_price:   self._last_class = +1; return +volume
            elif price < self._last_price: self._last_class = -1; return -volume
            elif self._last_class:         return self._last_class * volume
        return 0.0

    def _update_swing_points(self, price):
        if len(self.trades) < 5: return
        rp  = [t['price'] for t in list(self.trades)[-5:]]
        mid = rp[2]
        if mid == max(rp): self.price_highs.append(mid); self.cvd_at_highs.append(self.cvd_current)
        if mid == min(rp): self.price_lows.append(mid);  self.cvd_at_lows.append(self.cvd_current)

    def confirms_breakout(self, bias, lookback_ticks=30):
        if len(self.cvd_values) < lookback_ticks:
            return {'confirmed':False,'reason':'Insufficient data','cvd_slope':None}
        recent = list(self.cvd_values)[-lookback_ticks:]
        slope  = np.polyfit(range(len(recent)), recent, 1)[0]
        confirmed = slope > 0.5 if bias=='BULLISH' else slope < -0.5
        return {'confirmed':confirmed,'cvd_slope':round(slope,4),
                'cvd_current':round(self.cvd_current,0),
                'reason':'CVD confirms' if confirmed else 'CVD does not confirm'}

    def is_exhausted(self, bias, curl_window=10, curl_threshold=0.3):
        if len(self.cvd_values) < curl_window*2:
            return {'exhausted':False,'reason':'Insufficient data'}
        vals = list(self.cvd_values)
        rs   = np.polyfit(range(curl_window), vals[-curl_window:], 1)[0]
        ps   = np.polyfit(range(curl_window), vals[-curl_window*2:-curl_window], 1)[0]
        exhausted = (ps>0 and rs<-curl_threshold) if bias=='BULLISH' else (ps<0 and rs>curl_threshold)
        return {'exhausted':exhausted,'recent_slope':round(rs,4),'previous_slope':round(ps,4),
                'reason':'CVD curling' if exhausted else 'CVD intact'}

    def has_divergence(self, bias):
        if bias=='BULLISH':
            if len(self.price_lows) < 2: return {'divergence':False,'reason':'Not enough lows'}
            div = self.price_lows[-1] < self.price_lows[-2] and self.cvd_at_lows[-1] > self.cvd_at_lows[-2]
        else:
            if len(self.price_highs) < 2: return {'divergence':False,'reason':'Not enough highs'}
            div = self.price_highs[-1] > self.price_highs[-2] and self.cvd_at_highs[-1] < self.cvd_at_highs[-2]
        return {'divergence':div,'reason':'Divergence detected' if div else 'No divergence'}

    def evaluate(self, bias):
        c = self.confirms_breakout(bias)
        e = self.is_exhausted(bias)
        d = self.has_divergence(bias)
        ok = c['confirmed'] and not e['exhausted'] and not d['divergence']
        return {'tradeable':ok,'confirmation':c,'exhaustion':e,'divergence':d,
                'cvd_current':round(self.cvd_current,0),
                'reason':'CVD clear' if ok else 'CVD blocked: '+c['reason']+'|'+e['reason']+'|'+d['reason']}

    def reset_session(self):
        self.cvd_current=0.0; self.cvd_values.clear(); self.trades.clear()
        self.price_highs.clear(); self.price_lows.clear()
        self.cvd_at_highs.clear(); self.cvd_at_lows.clear()
        self._last_price=None; self._last_class=None
