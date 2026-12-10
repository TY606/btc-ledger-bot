"""BTC Ledger bot: relative trend following with drawdown control."""
import json
import sys

history = {}
position = None
entry_price = 0.0
step = 0
last_trade_step = -99
pending_asset = None


def trend_score(prices):
    if len(prices) < 25:
        return 0.0
    fast = sum(prices[-8:]) / 8
    slow = sum(prices[-24:]) / 24
    momentum = prices[-1] / prices[-25] - 1
    return fast / slow - 1 + 0.5 * momentum


for raw in sys.stdin:
    try:
        candle = json.loads(raw)
    except Exception:
        print('{"action":"hold"}', flush=True)
        continue
    asset = candle.get("asset")
    close = float(candle.get("close", 0) or 0)
    if not asset or close <= 0:
        print('{"action":"hold"}', flush=True)
        continue
    history.setdefault(asset, []).append(close)
    if pending_asset == asset:
        position = asset
        entry_price = close
        pending_asset = None
    score = trend_score(history[asset])
    action = {"action": "hold"}
    if position == asset:
        if close / entry_price - 1 < -0.02 or score < -0.004:
            action = {"action": "sell", "pct": 100}
            position = None
            last_trade_step = step
    elif position is None and pending_asset is None:
        if step - last_trade_step >= 24 and score > 0.001:
            rivals = [trend_score(h) for name, h in history.items() if name != asset]
            if all(score >= rival for rival in rivals):
                action = {"action": "buy", "pct": 40}
                pending_asset = asset
                last_trade_step = step
    print(json.dumps(action, separators=(",", ":")), flush=True)
    if asset == "RAY":
        step += 1
