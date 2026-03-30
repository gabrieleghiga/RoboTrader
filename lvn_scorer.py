class LVNScorer:
    def score_lvns(self, lvns, volume_map, current_price, bias):
        max_vol = max(volume_map.values()) if volume_map else 1
        scored  = []
        for lvn in lvns:
            if bias=='BULLISH' and lvn <= current_price: continue
            if bias=='BEARISH' and lvn >= current_price: continue
            vol       = volume_map.get(lvn, 0)
            thinness  = 1 - (vol / max_vol)
            proximity = 1 / (1 + abs(lvn - current_price))
            total     = thinness*0.5 + proximity*0.3 + 0.8*0.2
            scored.append({'price':lvn,'score':round(total,4),
                           'thinness':round(thinness,3),'proximity':round(proximity,3)})
        return sorted(scored, key=lambda x: x['score'], reverse=True)
