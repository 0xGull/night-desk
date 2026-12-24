# 1. SCOUT

**Job:** find Polymarket accounts that bet on Bitcoin, 5 minutes at a time.

**Run:** `python3 scan.py --hours 14`

**Rule:** at least 20 candles in the window. Ignore trades under $20.

**On the night in this repo:** `uid01` bet on 75 candles in 14 hours and stayed on one side in every one.

**Output line:** `SCOUT: <accounts found> accounts, <hours> hours`
