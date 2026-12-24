# 2. FILTER

**Job:** throw out accounts that cannot be copied.

**Rule:** if an account buys both UP and DOWN on the same candle, there is no direction to follow. Drop it when that happens on more than 10% of its candles.

**Why it matters:** looking at which side such an account ended up holding means looking into the future. Use only its first bet on each candle.

**On the night in this repo:** 0 two-sided candles out of 75.

**Output line:** `FILTER: <kept> kept, <dropped> dropped`
