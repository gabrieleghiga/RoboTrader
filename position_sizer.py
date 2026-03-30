import math
from config import RISK_PCT_PER_TRADE

class PositionSizer:
    def __init__(self, account_equity):
        self.equity = account_equity

    def calculate(self, entry, stop):
        risk_usd       = self.equity * RISK_PCT_PER_TRADE
        risk_per_share = abs(entry - stop)
        if risk_per_share == 0:
            return {'shares':0,'risk_usd':0,'reason':'Zero stop distance'}
        shares     = math.floor(risk_usd / risk_per_share)
        shares     = max(1, shares)
        max_shares = math.floor(self.equity * 0.20 / entry)
        shares     = min(shares, max_shares)
        return {'shares':shares,'notional':round(shares*entry,2),
                'risk_usd':round(shares*risk_per_share,2),
                'risk_pct':round(shares*risk_per_share/self.equity*100,2),
                'stop_range':round(risk_per_share,4)}

    def update_equity(self, new_equity): self.equity = new_equity
