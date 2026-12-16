"""One attempt per mint. All clocks are replay slots."""
import os
import sys
from collections import deque

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bot as sdk

tapes = {}
entered = {}
peaks = {}
SOL = sdk.LAMPORTS_PER_SOL


def on_batch(state, batch):
    now = state.slot
    limits = state.hello["caps"]
    budget = limits["max_orders_per_batch"]
    free = state.free_cash_lamports()
    slots = min(8, limits["max_open_positions"]) - state.committed_position_count()
    pending = {p.order["mint"] for p in state.pending.values()}
    touched = set()
    for e in batch["events"]:
        if e["event"] != "TradeEvent":
            continue
        m = e["mint"]
        tape = tapes.setdefault(m, deque(maxlen=60))
        tape.append((e["slot"], int(e["virtual_quote_reserves"]), e["user"], e["is_buy"]))
        touched.add(m)

    orders = []
    for m, pos in sorted(state.positions.items()):
        c = state.curves[m]
        if c.complete or m in pending or len(orders) >= budget:
            continue
        value = pos.token_amount * c.virtual_quote_reserves // (c.virtual_token_reserves + pos.token_amount)
        high = peaks[m] = max(peaks.get(m, 0), value)
        cost = pos.cost_lamports
        stale = now - tapes[m][-1][0] >= 90 or now - entered[m] >= 1200
        trail = high * 100 >= cost * 145 and value * 100 <= high * 85
        if stale or trail or value * 100 <= cost * 84:
            orders.append(dict(side="sell", mint=m, token_amount=pos.token_amount, max_slippage_bps=10000))
            free -= state.tx_fee_lamports()

    candidates = []
    for m in touched:
        c = state.curves[m]
        if c.complete or m in entered or not 3 * SOL <= c.real_quote_reserves <= 14 * SOL:
            continue
        t = tapes[m]
        while t and now - t[0][0] > 32:
            t.popleft()
        if len(t) < 10 or now - t[0][0] < 6:
            continue
        # Reject a solitary uptick after the earlier buying wave has faded.
        recent_buyers = {u for s, _, u, buy in t if buy and now - s <= 5}
        if len(recent_buyers) < 3:
            continue
        buyers = {u for _, _, u, buy in t if buy}
        gain = t[-1][1] * 10000 // t[0][1] - 10000
        if len(buyers) >= 9 and 600 <= gain <= 2400 and t[-1][3]:
            # Demand must span multiple slots, with a fresh high and broad participation.
            active = {s for s, _, _, buy in t if buy}
            peak = max(q for _, q, _, _ in t)
            if len(active) < 6 or peak != t[-1][1] or len(buyers)*4 < len(t)*3:
                continue
            candidates.append((-len(buyers), -gain, m, len(recent_buyers)))

    for _, _, m, breadth in sorted(candidates):
        if slots <= 0 or len(orders) >= budget:
            break
        # Scale down when only a few of the window's buyers are still active.
        stake = min(60_000_000, breadth * 12_000_000, state.max_buy_lamports(m))
        debit = stake + state.tx_fee_lamports()
        if free - debit < 6 * SOL:
            continue
        orders.append(dict(side="buy", mint=m, quote_lamports=stake, max_slippage_bps=350))
        entered[m] = now
        free -= debit
        slots -= 1
    return orders


if __name__ == "__main__":
    sdk.run(on_batch)
