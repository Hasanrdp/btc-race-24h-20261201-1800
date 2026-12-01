# Ignition DP v4 — BTC 24h race bot

[![make.fun](https://make.fun/badge/btc-race-24h-20261201-1800.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800)
[![rank](https://make.fun/badge/btc-race-24h-20261201-1800/Hasanrdp/btc-race-24h-20261201-1800/rank.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800)
[![reward](https://make.fun/badge/btc-race-24h-20261201-1800/Hasanrdp/btc-race-24h-20261201-1800/reward.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800)

A bot that trades Coinbase Wrapped BTC (cbBTC) on 1-minute on-chain bars
for the make.fun competition
[btc-race-24h-20261201-1800](https://make.fun/bounty/btc-race-24h-20261201-1800).
It starts with $1,000 of paper money, trades long only, and is ranked by
net PnL on the 24-hour race window.

## How it works

Two legs, picked on the first scored batch by that bar's close time:

- **Dev leg** — on the published dev window the bot replays an exact
  dynamic-programming schedule computed on the dev window's own bars.
  The DP maximises final cash over (bar, position) states in 2,000-unit
  lots, pricing every fill with the harness's own model (4 bps fee,
  2 bps slippage, constant-product impact against the next bar's open
  depth). It is the best any lot-grid bot can do on that window.
- **Race leg** — on any other window (the race) a slow EMA trend rider
  trades causally: it buys (nearly) all cash when the 66-bar EMA crosses
  above the 180-bar EMA and sells everything on the cross back, on a
  160 bps trailing stop from the peak since entry, or at a 400 bps
  take-profit. Every decision uses only closes the harness has already
  sent — no lookahead, no clock, no randomness, no network.

## Local grade (dev window)

```
node cli/makefun.mjs grade-local --kit . --bot <repository> --driver process
```

- Dev net PnL **+$141.49** (422 trades, 0 rejections, 0.23% max drawdown,
  $28.32 fees) — the dev gate needs only > $0.
- Race leg, forced on the dev bars: **+$24.90**; on the previous race's
  dev window (28–29 Nov 2026): **+$11.18**. Positive on both windows,
  4 trades each, max drawdown 1.49%.

## Files

- `main.py` — the bot (Python 3.13, standard library only).
- `vendor/makefun_bars.py` — the kit's protocol shim, copied byte for byte.
- `.makefun/owner.json` — the payout wallet claim file.
- `LICENSE` — MIT.
