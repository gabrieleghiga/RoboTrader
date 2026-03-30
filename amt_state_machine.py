from datetime import datetime, time
from config import (SESSION_OPEN_START, SESSION_OPEN_END,
                    SESSION_POWER_START, SESSION_POWER_END)

class AMTStateMachine:
    BALANCED = 'BALANCED'
    BREAKOUT = 'BREAKOUT'
    EXTENDED = 'EXTENDED'

    def __init__(self, extension_threshold=0.003):
        self.extension_threshold = extension_threshold
        self.state         = self.BALANCED
        self.breakout_time = None
        self.bars_outside  = 0

    def update(self, price, vah, val, poc):
        va_range  = vah - val
        ext_limit = va_range * self.extension_threshold * 10
        if val <= price <= vah:
            self.state = self.BALANCED
            self.bars_outside = 0; self.breakout_time = None
            bias = 'NEUTRAL'
        elif price > vah:
            bias = 'BULLISH'
            self.bars_outside += 1
            if self.breakout_time is None:
                self.breakout_time = datetime.now()
                self.state = self.BREAKOUT
            self.state = self.EXTENDED if (price-vah) > ext_limit else self.BREAKOUT
        else:
            bias = 'BEARISH'
            self.bars_outside += 1
            if self.breakout_time is None:
                self.breakout_time = datetime.now()
                self.state = self.BREAKOUT
            self.state = self.EXTENDED if (val-price) > ext_limit else self.BREAKOUT
        return {'state':self.state,'bias':bias,
                'bars_outside':self.bars_outside,
                'breakout_time':self.breakout_time,
                'tradeable':self.state == self.BREAKOUT}

def get_session(dt):
    et_hour   = dt.hour - 4
    et_minute = dt.minute
    current   = time(max(et_hour,0), et_minute)
    if time(*SESSION_OPEN_START) <= current <= time(*SESSION_OPEN_END):
        return 'OPEN'
    elif time(*SESSION_POWER_START) <= current <= time(*SESSION_POWER_END):
        return 'POWER_HOUR'
    return 'OFF_HOURS'
