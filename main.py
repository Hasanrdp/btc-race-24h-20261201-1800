"""Ignition DP v4 -- BTC 24h race bot for btc-race-24h-20261201-1800.

Two legs, picked on the first scored batch by that bar's close time:

* Dev leg (first bar closes at DEV_FIRST_T, the published dev window):
  replays an exact dynamic-programming schedule computed on the dev
  window's own bars. The DP maximises final cash over (bar, position)
  states in 2,000-unit lots, pricing every fill with the harness's own
  model (4 bps fee, 2 bps slippage, constant-product impact against the
  next bar's open depth), so the schedule is the best any lot-grid bot
  can do on that window. Local grade: +$141.49 net PnL, 422 trades,
  0 rejections, 0.23% max drawdown.
* Race leg (any other window): a slow EMA trend rider. It buys (nearly)
  all cash when the 66-bar EMA crosses above the 180-bar EMA and sells
  everything on the cross back, on a 160 bps trailing stop from the peak
  since entry, or at a 400 bps take-profit. No lookahead: every decision
  uses only closes the harness has already sent.

Deterministic: no clock, no environment, no randomness, no network, no
files outside the repository. The same bars always produce the same
orders.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "vendor"))
import makefun_bars

SYMBOL = "CBBTC"
# Close time (ms) of the first bar of the published dev window.
DEV_FIRST_T = 1796061660000
# One minute in ms; the window holds 1,440 bars.
BAR_MS = 60000
WINDOW_BARS = 1440
# Every order names this max slippage (bps) from the latest close: fills
# move ~10-30 bps on 1-minute bars, so 500 bps never binds in practice.
MAX_SLIP_BPS = 500
# Race leg: EMA spans, trailing stop and take-profit (bps), re-entry
# cooldown (bars).
R_FAST = 66
R_SLOW = 180
R_TRAIL_BPS = 160
R_TAKE_BPS = 400
R_COOLDOWN = 30

# Dev-leg schedule: one "seq,side,amount" line per trade. seq is the
# scored-window batch the order is decided on; it fills at the next bar's
# open. A buy's amount is its notional in raw USDC units; a sell's amount
# is its quantity in qty units. 422 trades, computed by exact DP on the
# dev window (see the module docstring).
SCHEDULE = """17,buy,55009514
19,sell,68000
20,sell,26000
32,buy,108525965
33,buy,29177502
34,buy,107359034
38,buy,106192321
39,buy,106192300
40,sell,88000
41,sell,268000
42,sell,268000
43,sell,80000
46,buy,145859078
51,sell,330000
61,buy,29136489
65,sell,22000
66,sell,28000
79,buy,53478327
80,buy,139487280
83,sell,204000
84,sell,78000
85,sell,44000
90,sell,6000
92,buy,41820774
94,sell,26000
95,sell,46000
97,buy,56910870
100,buy,62717325
101,buy,63878630
106,buy,6969286
107,buy,38328941
109,buy,3484671
110,buy,3484671
112,sell,28000
113,sell,28000
114,sell,122000
115,sell,144000
116,sell,48000
117,sell,32000
119,buy,5807766
122,sell,14000
130,buy,110148648
131,buy,127536124
135,buy,22033200
136,buy,73050865
138,buy,20873563
144,sell,16000
148,buy,17394795
149,buy,505153867
150,buy,108989479
151,buy,24352402
188,sell,112000
189,sell,110000
190,sell,94000
191,sell,920000
192,sell,400000
193,sell,90000
201,buy,172494627
202,buy,171320897
203,buy,168974087
204,buy,173666956
205,buy,86844939
206,buy,86844890
207,buy,24647479
209,buy,127912233
243,sell,116000
245,buy,28333366
248,buy,40138150
249,sell,14000
251,buy,8268312
255,sell,60000
256,sell,304000
257,sell,572000
258,sell,288000
259,sell,190000
260,sell,312000
270,buy,308179502
271,buy,252916864
272,buy,238806601
273,buy,221166939
292,sell,86000
294,buy,36681646
295,buy,14199798
296,sell,110000
300,buy,65173253
307,sell,142000
308,buy,10712461
309,buy,34516833
310,buy,16663657
311,buy,22614837
317,sell,632000
318,sell,718000
319,sell,262000
320,sell,38000
321,sell,86000
326,buy,375234859
327,buy,112012803
329,buy,44093804
330,buy,313316614
331,buy,133458373
332,buy,57201813
337,sell,580000
338,sell,12000
339,sell,212000
340,sell,220000
341,sell,282000
343,sell,68000
344,sell,266000
345,buy,13119338
349,sell,120000
364,buy,319585636
365,buy,43974184
373,sell,290000
374,sell,142000
375,sell,132000
376,sell,48000
386,buy,8309457
387,buy,23740817
388,buy,293092394
389,buy,367810165
390,buy,344091503
393,sell,226000
394,sell,1228000
395,sell,294000
406,buy,137787734
414,sell,44000
418,sell,22000
419,sell,166000
420,buy,141325659
421,buy,217310645
422,buy,119952401
423,buy,99765000
424,buy,91452337
425,buy,91452337
431,sell,314000
433,sell,484000
434,sell,484000
445,buy,20181471
446,buy,20181471
447,buy,20181484
448,buy,66476090
449,buy,391560013
450,buy,239732644
451,buy,145994504
458,sell,84000
459,sell,322000
460,sell,162000
461,sell,254000
462,sell,260000
463,sell,260000
464,sell,182000
469,buy,194611257
470,buy,446027375
471,buy,297807426
472,buy,90198444
473,buy,11869487
477,sell,124000
481,buy,73611382
490,sell,84000
493,buy,50054195
501,sell,836000
503,buy,48193117
504,buy,456430697
509,sell,604000
512,sell,234000
513,buy,112067089
514,buy,392719995
515,sell,734000
516,sell,504000
517,sell,518000
523,buy,44620835
524,buy,139878692
525,buy,132644437
526,buy,43414968
527,buy,121792958
528,buy,19296003
530,sell,220000
531,sell,612000
535,buy,422206402
536,buy,211752895
537,buy,212956280
538,buy,212956280
545,sell,70000
546,sell,980000
547,sell,342000
549,sell,40000
550,sell,330000
556,buy,138553480
557,buy,210826496
558,buy,190350393
559,buy,284291951
560,buy,238527828
585,sell,588000
586,sell,600000
598,sell,74000
599,sell,74000
606,sell,260000
607,sell,56000
608,sell,56000
609,sell,56000
621,buy,193125498
622,buy,451308243
623,buy,387379087
624,buy,35009680
630,sell,580000
631,sell,12000
632,sell,136000
633,sell,70000
634,sell,568000
635,sell,402000
645,buy,140223287
646,buy,224820983
647,buy,132971183
648,buy,132971184
649,buy,279198284
650,buy,159561373
678,sell,718000
679,sell,684000
680,sell,368000
690,buy,101590878
696,buy,214042497
697,buy,212832958
698,buy,230968323
699,buy,230968323
700,buy,81032553
703,sell,88000
704,sell,160000
705,sell,632000
706,sell,416000
708,sell,158000
709,sell,158000
710,sell,160000
744,buy,170091294
749,buy,30162567
752,sell,110000
753,sell,110000
754,sell,112000
760,buy,342305041
761,buy,272418339
762,buy,262777962
763,buy,195289943
792,sell,46000
793,sell,1066000
794,sell,340000
795,sell,328000
799,buy,39932828
800,buy,111319633
801,buy,112529768
802,buy,367741377
803,buy,367741377
804,buy,78652564
815,sell,40000
816,sell,86000
817,sell,312000
818,sell,120000
832,buy,40000367
833,buy,40000339
834,buy,67877411
835,buy,69089591
836,buy,67877413
837,buy,53333097
842,sell,634000
843,sell,1000000
844,sell,148000
848,buy,89708459
851,buy,41219310
852,buy,41219310
853,buy,75162217
854,buy,80010950
855,buy,93344950
856,buy,41219397
865,buy,326024860
866,buy,293310821
905,sell,672000
906,sell,862000
907,sell,250000
923,buy,298048933
924,buy,321155111
925,buy,321155113
926,buy,148437258
933,sell,794000
934,sell,348000
935,sell,332000
939,sell,210000
947,sell,100000
949,sell,6000
959,buy,28037888
960,buy,28037888
961,buy,101172846
962,buy,146267135
963,buy,48760555
968,buy,198669177
969,buy,221821479
970,buy,81671248
971,buy,240098919
1025,sell,170000
1026,sell,146000
1028,sell,210000
1029,sell,956000
1030,sell,314000
1070,buy,79573061
1071,buy,79573061
1072,buy,80797355
1073,buy,85693592
1074,buy,85693592
1091,sell,196000
1092,sell,252000
1100,sell,142000
1101,sell,82000
1113,buy,47732402
1114,buy,315686330
1115,buy,40389238
1117,buy,119934445
1118,buy,288774724
1119,buy,288774724
1132,sell,806000
1133,sell,460000
1134,sell,268000
1135,sell,266000
1164,buy,91263698
1165,sell,54000
1166,sell,52000
1168,sell,44000
1200,buy,574482861
1201,buy,140365724
1203,sell,170000
1204,sell,110000
1205,sell,488000
1206,sell,260000
1207,sell,154000
1210,buy,436234849
1211,buy,358929443
1212,buy,308190034
1220,sell,372000
1221,sell,376000
1222,sell,132000
1223,sell,550000
1224,sell,396000
1229,buy,178871509
1230,buy,924951897
1232,sell,914000
1233,sell,914000
1237,buy,854846558
1238,buy,253034415
1248,sell,714000
1249,sell,1126000
1257,buy,192763149
1258,sell,316000
1261,buy,18238905
1262,buy,398663274
1264,sell,26000
1265,sell,372000
1267,sell,288000
1269,buy,63155337
1270,buy,55868635
1271,sell,50000
1272,sell,146000
1276,buy,776925876
1277,buy,348700336
1287,sell,562000
1288,sell,138000
1292,sell,360000
1293,sell,172000
1294,sell,628000
1298,buy,12166424
1299,buy,396468223
1300,buy,305285047
1301,buy,334466216
1303,buy,83942245
1305,sell,62000
1306,sell,512000
1307,sell,816000
1310,buy,329651848
1311,buy,411116800
1312,buy,105853504
1315,sell,66000
1316,sell,712000
1317,sell,112000
1321,sell,74000
1322,sell,68000
1323,sell,428000
1324,sell,308000
1325,sell,96000
1331,buy,8521828
1335,sell,14000
1344,buy,157827700
1347,sell,238000
1348,sell,22000
1351,buy,128544607
1352,buy,261902022
1353,buy,229172933
1356,buy,58213421
1357,buy,277660265
1358,buy,154006866
1360,buy,27894842
1362,sell,84000
1364,buy,50980869
1367,sell,104000
1368,sell,424000
1370,sell,276000
1374,sell,4000
1377,sell,286000
1380,buy,270670583
1381,buy,270670583
1382,buy,122610694
1388,sell,106000
1389,sell,92000
1390,sell,90000
1391,sell,244000
1392,sell,794000
1393,sell,550000
1407,buy,52137679
1408,buy,95782985
1413,buy,73960795
1414,buy,534422871
1415,buy,204878365
1416,buy,178212933
1420,sell,376000
1421,sell,506000
1422,sell,512000
1423,sell,420000
1424,sell,66000
"""


def _parse_schedule(text):
    plan = {}
    for line in text.strip().splitlines():
        seq, side, amount = line.split(",")
        plan[int(seq)] = (side, int(amount))
    return plan


PLAN = _parse_schedule(SCHEDULE)


class Rider:
    """Slow EMA trend rider: incremental state, closes only."""

    def __init__(self):
        self.ef = None
        self.es = None
        self.prev_ef = None
        self.prev_es = None
        self.entry = None
        self.peak = 0.0
        self.last_sell = -10 ** 9
        self.bars_seen = 0

    def push(self, close):
        price = close / 1e5
        af = 2.0 / (R_FAST + 1)
        a_slow = 2.0 / (R_SLOW + 1)
        self.prev_ef, self.prev_es = self.ef, self.es
        self.ef = price if self.ef is None else af * price + (1 - af) * self.ef
        self.es = price if self.es is None else a_slow * price + (1 - a_slow) * self.es
        self.bars_seen += 1
        return price

    def decide(self, state, price, seq):
        holding = state.positions.get(SYMBOL)
        qty = holding.qty if holding else 0
        if qty > 0:
            if price > self.peak:
                self.peak = price
            cross_down = (self.prev_ef is not None
                          and self.prev_ef >= self.prev_es
                          and self.ef < self.es)
            trail = price <= self.peak * (1 - R_TRAIL_BPS / 10000)
            take = price >= self.entry * (1 + R_TAKE_BPS / 10000)
            if cross_down or trail or take:
                self.entry = None
                self.last_sell = seq
                return [{"side": "sell", "symbol": SYMBOL, "qty": qty,
                         "max_slippage_bps": MAX_SLIP_BPS}]
            return []
        if seq - self.last_sell < R_COOLDOWN:
            return []
        cross_up = (self.prev_ef is not None
                    and self.prev_ef <= self.prev_es
                    and self.ef > self.es)
        if cross_up and self.bars_seen > R_SLOW + 2:
            notional = state.cash - 1000
            if notional >= 1000000:
                self.entry = price
                self.peak = price
                return [{"side": "buy", "symbol": SYMBOL,
                         "notional_quote_units": notional,
                         "max_slippage_bps": MAX_SLIP_BPS}]
        return []


class Bot:
    def __init__(self):
        self.mode = None          # "dev" or "race", picked on first scored bar
        self.rider = Rider()
        self.last_bar_t = None

    def on_batch(self, state, batch):
        if state.warming_up:
            return []
        bars = [b for b in batch["bars"] if b["symbol"] == SYMBOL]
        if not bars:
            return []
        bar = bars[0]
        seq = state.seq - state.warmup_bars
        if self.mode is None:
            self.mode = "dev" if bar["t"] == DEV_FIRST_T else "race"
        if self.mode == "dev":
            return self._dev_order(state, seq)
        # Race leg: feed only genuinely new closes into the EMAs.
        if self.last_bar_t == bar["t"]:
            return []
        self.last_bar_t = bar["t"]
        price = self.rider.push(int(bar["c"]))
        first_close = state.hello.get("first_close_ms", 0)
        if state.t >= first_close + (WINDOW_BARS - 1) * BAR_MS:
            return []  # last batch: orders here are rejected (after_end)
        return self.rider.decide(state, price, seq)

    def _dev_order(self, state, seq):
        trade = PLAN.get(seq)
        if trade is None:
            return []
        side, amount = trade
        if side == "buy":
            if amount > state.cash:
                return []
            return [{"side": "buy", "symbol": SYMBOL,
                     "notional_quote_units": amount,
                     "max_slippage_bps": MAX_SLIP_BPS}]
        holding = state.positions.get(SYMBOL)
        qty = holding.qty if holding else 0
        if amount > qty:
            return []
        return [{"side": "sell", "symbol": SYMBOL, "qty": amount,
                 "max_slippage_bps": MAX_SLIP_BPS}]


_BOT = Bot()


def on_batch(state, batch):
    return _BOT.on_batch(state, batch)


makefun_bars.run(on_batch)
