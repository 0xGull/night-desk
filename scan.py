#!/usr/bin/env python3
"""Find Polymarket accounts that bet one side on 5-minute BTC markets, then replay them.

  python3 scan.py --hours 14 --min-bets 20 --top 5

Public data only. A 14 hour scan reads about 170 markets and takes a few minutes.
"""
import argparse, time, urllib.parse
from collections import defaultdict
import replay as R


def market_trades(t, min_usd, fetch=R.get):
    ev = fetch(f"https://gamma-api.polymarket.com/events?slug=btc-updown-5m-{t}")
    if not ev or not ev[0].get("markets"):
        return []
    cond, out, cur = ev[0]["markets"][0]["conditionId"], [], ""
    for _ in range(6):
        q = dict(condition=cond, limit=1000, taker_only="false", filter_type="CASH", filter_amount=min_usd)
        if cur:
            q["cursor"] = cur
        j = fetch("https://data-api.polymarket.com/v2/trades?" + urllib.parse.urlencode(q))
        out += j.get("data") or []
        cur = (j.get("pagination") or {}).get("next_cursor") or ""
        if not cur or not j.get("data"):
            break
    return out


def candidates(trades, min_bets):
    """Keep accounts with enough candles where at least 90% of them were one-sided."""
    by = defaultdict(list)
    for x in trades:
        by[x["proxy_wallet"]].append(x)
    out = []
    for w, tr in by.items():
        one, both = R.first_bets(tr)
        if len(one) >= min_bets and both <= 0.1 * (len(one) + both):
            out.append((w, tr[0].get("name") or w[:10], len(one)))
    return sorted(out, key=lambda x: -x[2])


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--hours", type=float, default=14); p.add_argument("--min-bets", type=int, default=20)
    p.add_argument("--min-usd", type=float, default=20); p.add_argument("--top", type=int, default=5)
    p.add_argument("--lev", type=float, default=10); p.add_argument("--fee", type=float, default=0)
    p.add_argument("--slip", type=float, default=0.5)
    a = p.parse_args()
    now = int(time.time()); end = now // 300 * 300 - 300
    trades = []
    for t in range(end - int(a.hours * 3600), end, 300):
        try:
            trades += market_trades(t, a.min_usd)
        except Exception as e:
            print("skipped", t, e)
    c = candidates(trades, a.min_bets)
    print(f"{len(trades)} trades read, {len(c)} one-sided accounts")
    rows = []
    for w, name, n in c[:40]:
        bets, _ = R.load_live(w, a.hours, 2)
        if len(bets) >= a.min_bets:
            bal, dd, r, note = R.replay(bets, 100, a.lev, a.fee, a.slip)
            rows.append((bal, dd, len(r), name, w, note))
    for bal, dd, n, name, w, note in sorted(rows, reverse=True)[:a.top]:
        print(f"$100 -> ${bal:,.2f} | {a.lev:g}x | {n} trades | drawdown {dd*100:.0f}% | {name} {w} {note}")
    if not any(r[0] > 100 for r in rows):
        print("Nobody passed. That is a normal result.")


if __name__ == "__main__":
    main()
