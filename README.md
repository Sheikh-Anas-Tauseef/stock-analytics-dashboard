# Stock Intelligence Platform

A full-stack financial data analytics platform that combines live market data (yfinance API), automated web scraping (BeautifulSoup), and an interactive dark-mode dashboard — all served through a production-ready Flask REST API.

> **Resume tagline:** *"Built an end-to-end stock analytics platform integrating live financial APIs and automated web scraping, with 5 REST endpoints and an interactive multi-stock dashboard deployed via Render."*

---

## Tech Stack

| Layer       | Technologies                                  |
|-------------|-----------------------------------------------|
| Backend     | Python 3, Flask, Flask-CORS                   |
| Data — API  | yfinance (live OHLCV, company metadata)       |
| Data — Scraping | BeautifulSoup4, Requests (revenue tables) |
| Frontend    | HTML5, CSS3, Chart.js (6 chart types)         |
| Deployment  | Render (free tier) / Railway                  |

---

## Features

### REST API (`app.py`)
| Endpoint | Description |
|----------|-------------|
| `GET /api/stock/{ticker}/info` | Company metadata — name, sector, P/E, market cap |
| `GET /api/stock/{ticker}/history?period=1y` | OHLCV price history via yfinance |
| `GET /api/stock/{ticker}/revenue` | Quarterly revenue scraped via BeautifulSoup |
| `GET /api/stock/{ticker}/summary` | Combined KPI summary for dashboard cards |
| `GET /api/compare?tickers=TSLA,AAPL&period=1y` | Normalised multi-stock performance comparison |

Supported tickers: TSLA · GME · AAPL · AMZN · MSFT · AMD · NVDA · NFLX

### Interactive Dashboard
- **6 KPI cards** — latest close, daily change %, 52W high/low, market cap, P/E, avg volume
- **Price chart** — line chart with color-coded trend (green/red) per period
- **Volume chart** — daily trading volume bar chart
- **Revenue chart** — quarterly revenue scraped from web (TSLA & GME)
- **Price vs Revenue** — overlay view of share price and quarterly revenue
- **Multi-stock comparison** — normalised to 100, toggle any combination of 5 tickers
- **Company info panel** — sector, industry, country, and business description

---

## Setup

```bash
git clone https://github.com/yourusername/stock-intelligence.git
cd stock-intelligence

python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

pip install -r requirements.txt
python app.py
```

Open http://localhost:5000

### API Examples

```bash
# Tesla live summary
curl "http://localhost:5000/api/stock/TSLA/summary"

# AAPL 2-year price history
curl "http://localhost:5000/api/stock/AAPL/history?period=2y"

# Tesla revenue (web scraped)
curl "http://localhost:5000/api/stock/TSLA/revenue"

# Normalised comparison: TSLA vs NVDA vs MSFT
curl "http://localhost:5000/api/compare?tickers=TSLA,NVDA,MSFT&period=1y"
```

---

## Resume Bullet Points

- Designed a 5-endpoint Flask REST API integrating the yfinance financial data library with BeautifulSoup web scraping to serve live stock data and quarterly revenue in JSON format
- Built an interactive dark-mode analytics dashboard with Chart.js featuring real-time multi-stock comparison, price-revenue correlation views, and period-selectable OHLCV charts
- Implemented a normalised return comparison engine allowing simultaneous benchmarking of up to 5 stocks across any time period
- Deployed a full-stack Python web application on Render with public API access

---

## Deployment (Render)

1. Push repo to GitHub
2. Render → New Web Service → connect repo
3. Build command: `pip install -r requirements.txt`
4. Start command: `gunicorn app:app`
5. Done — Render provides a public HTTPS URL

---

## Project Structure

```
stock-intelligence/
├── app.py              # Flask API — all 5 endpoints
├── templates/
│   └── index.html      # Full interactive dashboard
├── requirements.txt
└── README.md
```

---

## Data Sources
- **Live prices & metadata:** Yahoo Finance via `yfinance` library
- **Quarterly revenue:** IBM Skills Network hosted HTML pages (BeautifulSoup scraping)
