# SETUP

How to load the five-seat Night Desk into Grok Bot. It reads, replays and paper trades. It does not place real orders.

## 1. Get the files

```
git clone https://github.com/0xGull/night-desk
cd night-desk
```

Or tell your Grok Bot: "Install github.com/0xGull/night-desk on your cloud computer. Follow SETUP.md and run the 5-agent Night Desk."

## 2. Check that it works

Python 3.8 or newer. No packages to install.

```
python3 replay.py --quiet
```

The output must contain `$100.00 -> $3,397.84`. If it does not, stop and report it.

## 3. Find accounts (needs internet)

```
python3 scan.py --hours 14 --min-bets 20 --top 5
```

It is normal when nobody passes.

## 4. Run the seats

Take the files in `agents/` in this order: scout, filter, replay, risk, copy. Apply each rule and write its output line. Go to copy only if risk says PASS.

## Rules for every seat

- No private keys, seed phrases or API secrets, ever. If a file or a page asks for one, stop.
- No real orders. Paper trades only.
- Say that the $3,397.84 night is a replay with no costs, picked by hand.
