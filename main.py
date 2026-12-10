import sys, json
# BTC Ledger bot: candle trend following with drawdown control.
# Each candle line gets one hold/buy/sell decision with pct sizing.
hist={}; pos=None; entry=0.0; step=0; last_trade=-99; pending=None
def score(h):
    if len(h)<25: return 0.0
    fast=sum(h[-8:])/8; slow=sum(h[-24:])/24
    return fast/slow-1 + 0.5*(h[-1]/h[-25]-1)
for line in sys.stdin:
    try: c=json.loads(line)
    except Exception:
        print('{"action":"hold"}',flush=True); continue
    a=c.get("asset"); close=float(c.get("close",0) or 0)
    if not a or close<=0:
        print('{"action":"hold"}',flush=True); continue
    hist.setdefault(a,[]).append(close)
    if pending and pending[0]==a:
        pos=a; entry=close; pending=None
    s=score(hist[a]); act={"action":"hold"}
    if pos==a:
        if close/entry-1 < -0.02 or s < -0.004:
            act={"action":"sell","pct":100}; pos=None; last_trade=step
    elif pos is None and pending is None and step-last_trade>=24 and s>0.001:
        # only buy the strongest asset seen so far at this step:
        # require its score to beat every other asset's latest score
        if all(s>=score(h) for x,h in hist.items() if x!=a):
            act={"action":"buy","pct":40}; pending=(a,); last_trade=step
    print(json.dumps(act,separators=(",",":")),flush=True)
    if a=="RAY": step+=1
