import logging
from datetime import datetime, timedelta
from config import MAX_DAILY_LOSS_PCT, MAX_CONSECUTIVE_L, COOLDOWN_MINUTES, MAX_DRAWDOWN_PCT

logger = logging.getLogger('CircuitBreaker')

class CircuitBreaker:
    def __init__(self):
        self.daily_loss=0.0; self.consecutive_losses=0
        self.peak_equity=None; self.current_equity=None
        self.cooldown_until=None; self.halted=False; self.halt_reason=None

    def update_equity(self, equity):
        if self.peak_equity is None: self.peak_equity = equity
        self.current_equity = equity
        self.peak_equity = max(self.peak_equity, equity)

    def record_trade(self, pnl):
        self.daily_loss += min(pnl, 0)
        self.consecutive_losses = self.consecutive_losses+1 if pnl<0 else 0

    def is_trading_allowed(self):
        now = datetime.now()
        daily_limit = (self.peak_equity or 20000) * MAX_DAILY_LOSS_PCT
        if abs(self.daily_loss) >= daily_limit:
            return {'allowed':False,'reason':f'Daily loss: ${abs(self.daily_loss):.2f}','level':1}
        if self.consecutive_losses >= MAX_CONSECUTIVE_L:
            if self.cooldown_until is None:
                self.cooldown_until = now + timedelta(minutes=COOLDOWN_MINUTES)
            if now < self.cooldown_until:
                return {'allowed':False,'reason':f'{self.consecutive_losses} consecutive losses','level':2}
            else:
                self.cooldown_until=None; self.consecutive_losses=0
        if self.peak_equity and self.current_equity:
            dd = (self.peak_equity - self.current_equity) / self.peak_equity
            if dd >= MAX_DRAWDOWN_PCT:
                return {'allowed':False,'reason':f'Drawdown: {dd*100:.1f}%','level':3}
        return {'allowed':True,'reason':'OK','level':0}

    def reset_daily(self):
        self.daily_loss=0.0; self.consecutive_losses=0
        self.halted=False; self.halt_reason=None; self.cooldown_until=None
