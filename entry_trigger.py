import pandas as pd

class EntryTrigger:
    def __init__(self, volume_surge_multiplier=1.8, body_ratio_threshold=0.6):
        self.volume_surge_multiplier = volume_surge_multiplier
        self.body_ratio_threshold    = body_ratio_threshold

    def check(self, df, bias):
        if len(df) < 20:
            return {'triggered':False,'reason':'Not enough bars','body_ratio':0,'volume_surge':False}
        last      = df.iloc[-1]
        avg_vol   = df['volume'].iloc[-20:].mean()
        vol_surge = last['volume'] > avg_vol * self.volume_surge_multiplier
        rng       = last['high'] - last['low']
        if rng == 0:
            return {'triggered':False,'reason':'Zero range','body_ratio':0,'volume_surge':False}
        body_ratio    = abs(last['close'] - last['open']) / rng
        strong_candle = body_ratio >= self.body_ratio_threshold
        directional   = (last['close'] > last['open']) if bias=='BULLISH' else (last['close'] < last['open'])
        triggered     = vol_surge and strong_candle and directional
        return {'triggered':triggered,'volume_surge':vol_surge,
                'body_ratio':round(body_ratio,3),'directional_match':directional,
                'reason':'All conditions met' if triggered else 'Waiting for confirmation'}
