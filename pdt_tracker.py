from datetime import datetime, timedelta
from collections import deque
from config import PDT_LIMIT, PDT_SWING_FALLBACK
import logging

logger = logging.getLogger('PDTTracker')

class PDTTracker:
    def __init__(self):
        self.day_trades = deque()
        self.swing_positions = {}

    def _rolling_count(self):
        cutoff = datetime.now().date() - timedelta(days=7)
        self.day_trades = deque(t for t in self.day_trades if t['date'] >= cutoff)
        return len(self.day_trades)

    def can_day_trade(self):
        count = self._rolling_count()
        remaining = PDT_LIMIT - count
        if remaining > 0:
            return {'allowed':True,'mode':'DAY_TRADE','remaining':remaining,'used':count}
        if PDT_SWING_FALLBACK:
            return {'allowed':True,'mode':'SWING','remaining':0,'used':count}
        return {'allowed':False,'mode':'BLOCKED','remaining':0,'used':count}

    def record_day_trade(self, symbol):
        self.day_trades.append({'symbol':symbol,'date':datetime.now().date()})

    def open_swing(self, symbol, position):
        self.swing_positions[symbol] = {**position,'opened_at':datetime.now()}

    def close_swing(self, symbol):
        if symbol in self.swing_positions: del self.swing_positions[symbol]

    def get_swing_positions(self): return self.swing_positions

    def days_until_reset(self):
        if not self.day_trades: return 0
        oldest = min(t['date'] for t in self.day_trades)
        return max(0, (oldest + timedelta(days=7) - datetime.now().date()).days)

    def get_status(self):
        s = self.can_day_trade()
        s['days_until_reset'] = self.days_until_reset()
        s['swing_open'] = list(self.swing_positions.keys())
        return s
