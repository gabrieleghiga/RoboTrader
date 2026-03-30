from collections import defaultdict
import numpy as np

class TickVolumeProfile:
    def __init__(self, tick_size=0.25):
        self.tick_size  = tick_size
        self.volume_map = defaultdict(float)

    def on_tick(self, price, volume):
        rounded = round(round(price / self.tick_size) * self.tick_size, 4)
        self.volume_map[rounded] += volume

    def compute(self, value_area_pct=0.70, lvn_threshold=0.02):
        if not self.volume_map:
            return None
        prices  = sorted(self.volume_map.keys())
        volumes = [self.volume_map[p] for p in prices]
        total   = sum(volumes)
        poc_idx = volumes.index(max(volumes))
        poc     = prices[poc_idx]
        upper, lower = poc_idx, poc_idx
        accumulated  = volumes[poc_idx]
        target = total * value_area_pct
        while accumulated < target:
            up = volumes[upper+1] if upper+1 < len(volumes) else 0
            dn = volumes[lower-1] if lower-1 >= 0 else 0
            if up >= dn and upper+1 < len(volumes):
                upper += 1; accumulated += up
            elif lower-1 >= 0:
                lower -= 1; accumulated += dn
            else:
                break
        vah  = prices[upper]
        val  = prices[lower]
        thr  = max(volumes) * lvn_threshold
        lvns = [prices[i] for i,v in enumerate(volumes) if v < thr]
        return {'poc':poc,'vah':vah,'val':val,'lvns':lvns,
                'prices':prices,'volumes':volumes}
