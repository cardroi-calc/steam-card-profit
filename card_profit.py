"""Single-game Steam trading-card profit lookup.

Usage:
    python card_profit.py <appid> <buy_price_usd>

Prints the game name, set size, median card price, expected drops, net (after
Steam Market's 15% fee), profit, ROI, and a one-word verdict.

Defaults:
    drop_rate = 0.5  (override with --drop-rate)
    fee       = 0.15 (override with --fee)
"""

import argparse
import statistics
import sys

import httpx

USDT_FEE_DEFAULT = 0.15
DROP_RATE_DEFAULT = 0.5
USDT_USDT_CONTRACT = "STEAM_COMMUNITY"  # not used; left as marker

UA = "Mozilla/5.0 cardroi-public/1.0"
APP_DETAILS = "https://store.steampowered.com/api/appdetails"
MARKET_SEARCH = "https://steamcommunity.com/market/search/render/"


def fetch_name(client, appid):
    r = client.get(APP_DETAILS, params={"appids": appid, "filters": "basic"})
    r.raise_for_status()
    entry = r.json().get(str(appid), {})
    if entry.get("success"):
        return entry["data"]["name"]
    return None


def fetch_cards(client, appid):
    r = client.get(MARKET_SEARCH, params={
        "appid": 753,
        "category_753_Game[]": f"tag_app_{appid}",
        "category_753_item_class[]": "tag_item_class_2",
        "category_753_cardborder[]": "tag_cardborder_0",
        "norender": 1,
        "start": 0,
        "count": 30,
    })
    r.raise_for_status()
    results = r.json().get("results") or []
    prices = [it["sell_price"] / 100 for it in results if it.get("sell_price") is not None]
    if not results:
        return (0, 0.0)
    avg = round(statistics.median(prices), 3) if prices else 0.0
    return (len(results), avg)


def verdict(profit):
    if profit > 0.01:
        return "PROFIT"
    if profit < -0.01:
        return "LOSS"
    return "BREAKEVEN"


def main():
    p = argparse.ArgumentParser()
    p.add_argument("appid", type=int)
    p.add_argument("buy_price", type=float)
    p.add_argument("--drop-rate", type=float, default=DROP_RATE_DEFAULT)
    p.add_argument("--fee", type=float, default=USDT_FEE_DEFAULT)
    args = p.parse_args()

    with httpx.Client(headers={"User-Agent": UA}, timeout=20.0) as c:
        name = fetch_name(c, args.appid) or f"AppID {args.appid}"
        set_size, avg_card = fetch_cards(c, args.appid)

    if set_size == 0:
        print(f"{name} (AppID {args.appid})")
        print("  No trading cards available on Steam Community Market.")
        sys.exit(2)

    expected_drops = set_size * args.drop_rate
    gross = expected_drops * avg_card
    net = gross * (1 - args.fee)
    profit = net - args.buy_price
    roi = profit / args.buy_price * 100 if args.buy_price > 0 else float("inf")

    print(f"{name} (AppID {args.appid})")
    print(f"  Set size:    {set_size} cards")
    print(f"  Avg card:    ${avg_card:.2f}")
    print(f"  Drop rate:   {args.drop_rate * 100:.0f}%   (-> expected {expected_drops:.1f} drops)")
    print(f"  Steam fee:   {args.fee * 100:.0f}%")
    print(f"  Net:         ${net:.2f}")
    print(f"  Buy:         ${args.buy_price:.2f}")
    print(f"  Profit:      ${profit:+.2f}   (ROI {roi:+.1f}%)")
    print(f"  Verdict:     {verdict(profit)}")


if __name__ == "__main__":
    main()
