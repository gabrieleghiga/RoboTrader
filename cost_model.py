class CostModel:
    def __init__(self, commission_per_share=0.005, min_commission=1.00):
        self.commission_per_share = commission_per_share
        self.min_commission = min_commission

    def total_cost(self, price, shares):
        notional = price * shares
        comm     = max(self.commission_per_share * shares, self.min_commission) * 2
        sec_fee  = 0.0000278 * notional
        finra    = min(0.000119 * shares, 5.95)
        return round(comm + sec_fee + finra, 4)

    def adjusted_rr(self, entry, target, stop, direction, shares):
        gross_reward = abs(target - entry) * shares
        gross_risk   = abs(entry  - stop)  * shares
        cost         = self.total_cost(entry, shares)
        net_reward   = gross_reward - cost
        net_risk     = gross_risk   + cost
        net_rr       = round(net_reward / net_risk, 2) if net_risk > 0 else 0
        return {
            'gross_rr':    round(gross_reward/gross_risk,2) if gross_risk>0 else 0,
            'net_rr':      net_rr,
            'gross_reward':round(gross_reward,2),
            'net_reward':  round(net_reward,2),
            'gross_risk':  round(gross_risk,2),
            'total_cost':  round(cost,4),
            'viable':      net_rr >= 1.5
        }
