# Night Desk

Takes 5-minute Bitcoin Up/Down bets from a Polymarket account and replays them as leveraged BTC trades.

He bets UP, it goes long. He bets DOWN, it goes short. In when the candle opens, out 5 minutes later.

![terminal](terminal.jpg)

## The night

Account `uid01`, `0x3c4009ef2bb8a72eb0ceed865db1d9def63ab004`, Dec 3, 4:35 PM to Dec 4, 6:35 AM ET. 75 bets, one side only.

| Start with $100 | End |
|---|---|
| His exact bets on Polymarket, before fees | $2,175.21 |
| Same bets as BTC trades at 40x, no costs | $3,397.84 |

## Five agents

| Agent | Job |
|---|---|
| [scout](agents/scout.md) | finds accounts that bet on 5-minute Bitcoin candles |
| [filter](agents/filter.md) | drops everyone who bets both sides |
| [replay](agents/replay.md) | checks if the bets would make money in trading |
| [risk](agents/risk.md) | says no |
| [copy](agents/copy.md) | follows the account that passed, on paper |

Tell your Grok Bot: "Install github.com/0xGull/night-desk on your cloud computer. Follow SETUP.md and run the 5-agent Night Desk."

## Run it

Python 3.8+, nothing to install.

```
python3 replay.py
python3 replay.py --slip 0.5
python3 replay.py --lev 20
python3 replay.py --address 0x... --hours 24
python3 scan.py --hours 14
```

The first three work offline from `data/`. `--address` and `scan.py` download public data from Polymarket and Binance.

## What costs and leverage do to the same night

| Setup | $100 becomes |
|---|---|
| 40x, no costs | $3,397.84 |
| 40x, slippage 0.5 bps per side | $2,537.47 |
| 40x, slippage 1 bps per side | $1,892.70 |
| 40x, fee 4.5 bps per side | $234.99 |
| 20x, no costs | $824.44 |
| 40x with a 20% drawdown stop | $196.65, stopped after 10 trades |
| 42x | $0, liquidated |

## Read this first

- This is a replay, not real money. The night was picked by hand because Bitcoin was very volatile.
- The account itself is slightly negative overall since it joined.
- The liquidation check assumes a 1.2% maintenance margin. At 40x the closest call was a 1.27% move against the trade.
- `worst_move_bps` in the data file is filled in only for the six largest moves against a trade. The rest are smaller and cannot trigger liquidation at 50x or below.
- The scripts only read public data. They cannot place orders and never ask for a key.
- Not financial advice.

`PROMPT.md` has the prompt for your Grok Bot.
