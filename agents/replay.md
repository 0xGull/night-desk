# 3. REPLAY

**Job:** check if the bets would have made money in trading.

**Run:** `python3 replay.py` for the night in this repo, `python3 replay.py --address 0x... --hours 24` for any other account.

**Rule:** UP = long, DOWN = short. In at the candle open, or 2 seconds after the bet if it came later. Out at the candle close. Always run it again with `--slip 0.5` and with the real fee of your platform.

**On the night in this repo:** $100 to $3,397.84 at 40x with no costs, $2,537.47 with 0.5 bps slippage per side, $234.99 with a 4.5 bps fee per side.

**Output line:** `REPLAY: $100 -> $<end>, <green> green of <trades>, costs <fee + slippage>`
