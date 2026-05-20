# Steam Card Profit Formula (free)

The bare math + a tiny Python reference for figuring out whether a Steam game is worth buying *purely* for the trading cards it drops.

This repo intentionally ships only the formula and a single-game lookup helper. There is no full 50-game spreadsheet or batched Steam Market scraper here — those live in the paid kit. Everything in this repo is reproducible by hand or with an LLM.

## The formula

```
expected_drops = set_size × drop_rate          (default drop_rate = 0.5)
gross          = expected_drops × avg_card_price
net            = gross × (1 − steam_fee)       (default steam_fee = 0.15)
profit         = net − buy_price
roi_pct        = profit / buy_price × 100
```

A game "pays itself back in cards" if `buy_price < net`. In practice:

- **Free packages** (via ASF FreePackages plugin): infinite ROI — `net > 0, buy = 0`
- **Retail at $5+**: almost never covers
- **Sale $0.49 indies**: covers ~30% of the time, depends on set size + average card price
- **Mystery bundles** ($1.99 / 5 games): the bundle usually loses money in aggregate but typically contains 1 profitable game

## Single-game lookup

```bash
pip install httpx
python card_profit.py 391540 0.49
# 391540 = Undertale's Steam AppID
```

Output:
```
Undertale (AppID 391540)
  Set size:    5 cards
  Avg card:    $0.16
  Drop rate:   50%   (-> expected 2.5 drops)
  Steam fee:   15%
  Net:         $0.34
  Buy:         $0.49
  Profit:      -$0.15   (ROI -30.6%)
  Verdict:     LOSS
```

Uses two Steam endpoints, no API key:
- `store.steampowered.com/api/appdetails` for the game name
- `steamcommunity.com/market/search/render/` filtered to `tag_item_class_2` (Trading Card) and `tag_cardborder_0` (non-foil) for set size and median price

## Limitations of this free reference

- One game at a time. Scanning 50 games is ~100 sequential API calls — possible to write yourself, but Steam's Community Market rate-limits aggressively and the scraper needs to handle that politely.
- No spreadsheet output. The formula + lookup gives you numbers; turning them into a sortable, conditionally-formatted decision sheet is on you.
- No drop-rate calibration. The default 50% assumes typical accumulation behavior; real numbers vary per game and account type.

If you want a ready-to-run version with all of the above baked in, see [Where to find the paid kit](#paid-kit) below. Otherwise the formula above is everything you need to roll your own.

## Sources & sanity checks

Numbers cross-check against:
- [SteamDB](https://steamdb.info/) — set size and badge data per AppID
- Steam Community Market UI — median sell price (filter to Trading Card, exclude foil)
- The 15% Steam Market fee is documented in Steam's [Marketplace FAQ](https://help.steampowered.com/en/faqs/view/061B-A565-CF3F-2C75)

## <a name="paid-kit"></a>Where to find the paid kit

If you don't want to write the scraper yourself, I ship a packaged version:

- 50-game xlsx with formulas + conditional formatting (red/green/yellow)
- `update_prices.py` that fetches set sizes + median card prices for the whole sheet in one command, ~2 min
- README with quick-start, math walkthrough, list of sites for cheap card-bearing games

Delivery: Telegram bot, 6.99 USDT TRC20, instant ZIP. Landing page with screenshots: <https://cardroi-steam-cards.surge.sh>

If you want the kit but the Telegram-USDT path doesn't work for you, open an Issue.

## License

MIT. Use the formula and the lookup script however you like.
