#!/usr/bin/env python3
"""Night Desk: replay 5-minute BTC Up/Down bets from Polymarket as leveraged BTC trades.

  python3 replay.py                          the night from the post, offline
  python3 replay.py --slip 0.5 --fee 0       add slippage (bps per side)
  python3 replay.py --address 0x... --hours 24    any account, live public data

It only reads public data. It cannot place orders and never asks for a key.
"""
import argparse, csv, json, os, re, time, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
MAINT = 0.012  # maintenance margin used for the liquidation check


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "night-desk"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def load_csv(path):
    out = []
    for r in csv.DictReader(open(path)):
        out.append(dict(t=int(r["candle_start_unix"]), label=r["candle_start_et"] + " ET", side=r["side"],
                        o=float(r["btc_open"]), c=float(r["btc_close"]),
                        worst=float(r["worst_move_bps"] or 0) / 1e4, poly=float(r["poly_pnl_usd"])))
    return out


def first_bets(trades):
    """First BUY in every 5-minute BTC market. Markets where both sides were bought are skipped."""
    seen, both = {}, set()
    for x in sorted(trades, key=lambda x: x["timestamp"]):
        m = re.match(r"btc-updown-5m-(\d+)$", x["slug"])
        if not m or x["side"] != "BUY":
            continue
        t, side = int(m.group(1)), x["outcome"].upper()
        if t not in seen:
            seen[t] = (side, x["timestamp"])
        elif seen[t][0] != side:
            both.add(t)
    return {t: v for t, v in seen.items() if t not in both}, len(both)


def load_live(address, hours, delay, fetch=get, now=None):
    now = int(now or time.time())
    trades, cur = [], ""
    while True:
        q = dict(user=address, limit=1000, taker_only="false", start=now - int(hours * 3600), end=now)
        if cur:
            q["cursor"] = cur
        j = fetch("https://data-api.polymarket.com/v2/trades?" + urllib.parse.urlencode(q))
        trades += j.get("data") or []
        cur = (j.get("pagination") or {}).get("next_cursor") or ""
        if not cur or not j.get("data"):
            break
    bets, skipped = first_bets(trades)
    out = []
    for t, (side, ts) in sorted(bets.items()):
        start = max(ts + delay, t)
        if start > t + 280 or t + 300 > now:
            continue
        k = fetch("https://data-api.binance.vision/api/v3/klines?" + urllib.parse.urlencode(
            dict(symbol="BTCUSDT", interval="1s", startTime=start * 1000, endTime=(t + 300) * 1000 - 1, limit=1000)))
        if not k:
            continue
        o, c = float(k[0][1]), float(k[-1][4])
        worst = 1 - min(float(x[3]) for x in k) / o if side == "UP" else max(float(x[2]) for x in k) / o - 1
        out.append(dict(t=t, label=time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime(t)), side=side, o=o, c=c,
                        worst=max(0, worst), poly=None))
    return out, skipped


def replay(bets, start, lev, fee, slip, stop=None):
    bal = peak = start
    dd, rows, note = 0.0, [], ""
    for b in bets:
        d = 1 if b["side"] == "UP" else -1
        if 1 / lev - b["worst"] <= MAINT * (1 - d * b["worst"]):
            rows.append((b, -bal, 0.0))
            bal, dd, note = 0.0, 1.0, "LIQUIDATED at " + b["label"]
            break
        r = d * (b["c"] / b["o"] - 1) - 2 * (fee + slip) / 1e4
        pnl = bal * lev * r
        bal += pnl
        rows.append((b, pnl, bal))
        if bal <= 0:
            bal, dd, note = 0.0, 1.0, "WIPED OUT at " + b["label"]
            break
        peak = max(peak, bal)
        dd = max(dd, 1 - bal / peak)
        if stop and 1 - bal / peak >= stop / 100:
            note = "STOPPED by the drawdown limit at " + b["label"]
            break
    return bal, dd, rows, note


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--address"); p.add_argument("--hours", type=float, default=24)
    p.add_argument("--start", type=float, default=100); p.add_argument("--lev", type=float, default=40)
    p.add_argument("--fee", type=float, default=0, help="bps per side"); p.add_argument("--slip", type=float, default=0, help="bps per side")
    p.add_argument("--delay", type=int, default=2, help="seconds after the bet"); p.add_argument("--stop", type=float, help="max drawdown, percent")
    p.add_argument("--quiet", action="store_true")
    a = p.parse_args()
    if not 1 <= a.lev <= 50:
        p.error("--lev must be between 1 and 50")
    if a.address:
        bets, skipped = load_live(a.address, a.hours, a.delay)
        print(f"{len(bets)} one-sided bets found, {skipped} two-sided markets skipped")
    else:
        bets = load_csv(os.path.join(HERE, "data", "uid01_dec3_dec4.csv"))
    if not bets:
        print("Nothing to replay"); return
    bal, dd, rows, note = replay(bets, a.start, a.lev, a.fee, a.slip, a.stop)
    if not a.quiet:
        for i, (b, pnl, x) in enumerate(rows, 1):
            print(f"{i:>3}  {b['label']:<22} {'LONG ' if b['side']=='UP' else 'SHORT'} {b['o']:>10.2f} -> {b['c']:>10.2f}  {pnl:>+10.2f}  {x:>10.2f}")
    win = sum(r[1] > 0 for r in rows)
    print(f"\n${a.start:,.2f} -> ${bal:,.2f} | {a.lev:g}x | {len(rows)} trades, {win} green, {len(rows)-win} not | max drawdown {dd*100:.0f}% | fee {a.fee:g} + slippage {a.slip:g} bps per side")
    if note: print(note)
    if bets[0]["poly"] is not None:
        print(f"Same bets on Polymarket, his own sizes, before fees: +${sum(b['poly'] for b in bets):,.2f}")


if __name__ == "__main__":
    main()
