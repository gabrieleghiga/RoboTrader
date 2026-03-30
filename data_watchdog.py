from datetime import datetime
import logging

logger = logging.getLogger('DataWatchdog')

class DataWatchdog:
    def __init__(self, max_tick_gap_seconds=30):
        self.max_gap = max_tick_gap_seconds
        self.last_tick_time = None

    def on_tick(self):
        self.last_tick_time = datetime.now()

    def check(self):
        if self.last_tick_time is None:
            return {'healthy':False,'reason':'No ticks received yet'}
        gap = (datetime.now() - self.last_tick_time).total_seconds()
        if gap > self.max_gap:
            return {'healthy':False,'reason':f'No tick for {gap:.0f}s'}
        return {'healthy':True,'last_tick_seconds_ago':round(gap,1)}
