import asyncio, logging
from ib_insync import IB

logger = logging.getLogger('IBConnectionManager')

class IBConnectionManager:
    def __init__(self, host, port, client_id, max_retries=10, retry_delay=5):
        self.ib = IB()
        self.host=host; self.port=port; self.client_id=client_id
        self.max_retries=max_retries; self.retry_delay=retry_delay
        self._connected=False; self._on_reconnect_callbacks=[]

    def on_reconnect(self, cb): self._on_reconnect_callbacks.append(cb)

    async def connect_with_retry(self):
        for attempt in range(1, self.max_retries+1):
            try:
                await self.ib.connectAsync(self.host, self.port, clientId=self.client_id)
                self._connected = True
                logger.info(f'Connected (attempt {attempt})')
                self._fire_reconnect_callbacks()
                return True
            except Exception as e:
                logger.warning(f'Attempt {attempt} failed: {e}')
                await asyncio.sleep(self.retry_delay * attempt)
        return False

    async def heartbeat_loop(self, interval=30):
        while True:
            await asyncio.sleep(interval)
            if not self.ib.isConnected():
                logger.warning('Heartbeat lost - reconnecting...')
                self._connected = False
                await self.connect_with_retry()

    def _fire_reconnect_callbacks(self):
        for cb in self._on_reconnect_callbacks:
            try: cb(self.ib)
            except Exception as e: logger.error(f'Reconnect cb failed: {e}')

    def disconnect(self): self.ib.disconnect(); self._connected=False
