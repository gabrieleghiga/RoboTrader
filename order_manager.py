from ib_insync import MarketOrder, LimitOrder, StopOrder
from config import TRADING_MODE
import logging

logger = logging.getLogger('OrderManager')

class OrderManager:
    def __init__(self, ib, contract):
        self.ib = ib; self.contract = contract
        self.mode = TRADING_MODE

    def place_trade(self, signal, shares):
        if signal['signal'] == 'NO_TRADE': return None
        direction    = signal['signal']
        target       = signal['target']
        stop         = signal['stop']
        action       = 'BUY'  if direction=='LONG'  else 'SELL'
        close_action = 'SELL' if direction=='LONG'  else 'BUY'
        logger.info(f'[{self.mode}] {direction} {shares} shares | TP:{target} SL:{stop}')
        entry_order = MarketOrder(action,       shares)
        tp_order    = LimitOrder(close_action,  shares, target)
        sl_order    = StopOrder(close_action,   shares, stop)
        trade    = self.ib.placeOrder(self.contract, entry_order)
        tp_trade = self.ib.placeOrder(self.contract, tp_order)
        sl_trade = self.ib.placeOrder(self.contract, sl_order)
        return {'trade':trade,'tp':tp_trade,'sl':sl_trade,'mode':self.mode}

    def place_paper_trade(self, signal, shares):
        return self.place_trade(signal, shares)
