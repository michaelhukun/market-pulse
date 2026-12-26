"""Fetch delayed market data and headlines into data/market.json (standard library only)."""
import json
import sys
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path

SYMBOLS = {
    "Indices": {"^GSPC": "S&P 500", "^DJI": "Dow Jones", "^IXIC": "Nasdaq", "^FTSE": "FTSE 100",
                "^N225": "Nikkei 225", "^HSI": "Hang Seng", "^STI": "Straits Times"},
    "Stocks": {"AAPL": "Apple", "MSFT": "Microsoft", "NVDA": "NVIDIA", "AMZN": "Amazon",
               "GOOGL": "Alphabet", "META": "Meta", "TSLA": "Tesla", "JPM": "JPMorgan Chase",
               "D05.SI": "DBS Group", "O39.SI": "OCBC", "Z74.SI": "Singtel"},
    "Commodities & rates": {"GC=F": "Gold", "CL=F": "WTI crude oil", "^TNX": "US 10-year yield"},
    "FX": {"SGD=X": "USD/SGD", "EURUSD=X": "EUR/USD", "JPY=X": "USD/JPY"},
    "Crypto": {"BTC-USD": "Bitcoin", "ETH-USD": "Ethereum"},
}
FEEDS = {
    "CNBC": "https://www.cnbc.com/id/100003114/device/rss/rss.html",
    "MarketWatch": "https://feeds.content.dowjones.io/public/rss/mw_topstories",
    "Yahoo Finance": "https://feeds.finance.yahoo.com/rss/2.0/headline?s=%5EGSPC&region=US&lang=en-US",
}
OUT = Path(__file__).parent / "data" / "market.json"


def get(url):
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(request, timeout=20) as response:
        return response.read()


def chart(symbol, span, interval):
    url = (f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(symbol)}"
           f"?range={span}&interval={interval}")
    result = json.loads(get(url))["chart"]["result"][0]
    closes = result.get("indicators", {}).get("quote", [{}])[0].get("close", [])
    points = [[t, round(c, 4)] for t, c in zip(result.get("timestamp", []), closes) if c is not None]
    return result["meta"], points


def quote(symbol, name, group):
    meta, intraday = chart(symbol, "1d", "5m")
    _, daily = chart(symbol, "1y", "1d")
    return {"symbol": symbol, "name": name, "group": group, "currency": meta.get("currency", ""),
            "price": meta["regularMarketPrice"], "prev": meta.get("chartPreviousClose"),
            "time": meta.get("regularMarketTime"), "intraday": intraday, "daily": daily}


def headlines(source, url):
    items = []
    for item in ET.fromstring(get(url)).iter("item"):
        title, link = (item.findtext("title") or "").strip(), (item.findtext("link") or "").strip()
        if not title or not link.startswith("https://"):
            continue
        try:
            stamp = int(parsedate_to_datetime(item.findtext("pubDate")).timestamp())
        except (TypeError, ValueError):
            stamp = None
        items.append({"source": source, "title": title, "link": link, "time": stamp})
    return items[:10]


def main():
    quotes, news, errors = [], [], []
    for group, members in SYMBOLS.items():
        for symbol, name in members.items():
            try:
                quotes.append(quote(symbol, name, group))
            except Exception as error:  # one bad symbol must not stop the rest
                errors.append(f"{symbol}: {error}")
            time.sleep(0.2)
    for source, url in FEEDS.items():
        try:
            news += headlines(source, url)
        except Exception as error:
            errors.append(f"{source}: {error}")
    print(f"{len(quotes)} quotes, {len(news)} headlines, {len(errors)} errors", *errors, sep="\n")
    total = sum(len(members) for members in SYMBOLS.values())
    if len(quotes) < total / 2:
        sys.exit("Too many failures; keeping the previously deployed data.")
    news.sort(key=lambda n: n["time"] or 0, reverse=True)
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps({"updated": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                               "quotes": quotes, "news": news}, separators=(",", ":")), encoding="utf-8")


if __name__ == "__main__":
    main()
