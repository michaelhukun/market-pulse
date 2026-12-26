# Market Pulse

An installable financial dashboard: indices, stocks, commodities, FX, crypto and headlines.

## Run locally

```
python fetch_data.py
python -m http.server 8000
```

Open http://localhost:8000.

## Deploy

1. Push this folder to its own GitHub repository (branch `main`).
2. In **Settings → Pages**, set **Source** to **GitHub Actions**.
3. Run the "Refresh data and deploy" workflow from the **Actions** tab.

The workflow fetches data and redeploys about every 15 minutes. GitHub can delay scheduled runs, and disables them in public repositories after 60 days without activity.

## Install as an app

Open the site in Chrome or Edge and choose **Install app**. On iPhone, use Safari's **Share → Add to Home Screen**.

## Data

Quotes come from an unofficial Yahoo Finance endpoint and may break without notice. Headlines come from CNBC, MarketWatch and Yahoo RSS feeds. Crypto and FX chips come from CoinGecko and Frankfurter. Check each provider's terms before republishing their data. Not investment advice.
