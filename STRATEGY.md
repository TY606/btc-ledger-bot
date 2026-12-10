# Strategy

For ETH, SOL, and RAY quoted against BTC, compare the 8-candle mean
with the 24-candle mean and add half of 24-candle momentum.
Hold at most one position. Buy 40% only in the strongest asset
when its score exceeds 0.1%. Exit fully on a 2% stop-loss or
when the score falls below -0.4%. Wait 24 steps between entries
to limit fee churn and keep drawdown shallow.
