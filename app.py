"""
Stock Intelligence Platform — Flask REST API
============================================
End-to-end financial data project combining:
  - Live stock data via yfinance API
  - Revenue data via BeautifulSoup web scraping
  - Interactive Plotly dashboards via REST endpoints
Author: [Your Name]
"""

import json
import re
import requests
from flask import Flask, jsonify, render_template, request
from flask_cors import CORS
import yfinance as yf
import pandas as pd
from bs4 import BeautifulSoup

app = Flask(__name__)
CORS(app)

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

REVENUE_URLS = {
    "TSLA": "https://cf-courses-data.s3.us.cloud-object-storage.appdomain.cloud/IBMDeveloperSkillsNetwork-PY0220EN-SkillsNetwork/labs/project/revenue.htm",
    "GME":  "https://cf-courses-data.s3.us.cloud-object-storage.appdomain.cloud/IBMDeveloperSkillsNetwork-PY0220EN-SkillsNetwork/labs/project/stock.html",
}

SUPPORTED_TICKERS = ["TSLA", "GME", "AAPL", "AMZN", "MSFT", "AMD", "NVDA", "NFLX"]


# ---------------------------------------------------------------------------
# Helper functions
# ---------------------------------------------------------------------------

def fetch_stock_history(ticker: str, period: str = "5y") -> pd.DataFrame:
    """Pull OHLCV history from yfinance and return a clean DataFrame."""
    stock = yf.Ticker(ticker)
    df = stock.history(period=period)
    df.reset_index(inplace=True)
    df["Date"] = pd.to_datetime(df["Date"]).dt.strftime("%Y-%m-%d")
    df = df[["Date", "Open", "High", "Low", "Close", "Volume"]].round(2)
    return df


TICKER_META = {
    "TSLA": {"name": "Tesla, Inc.",                   "sector": "Consumer Cyclical",  "industry": "Auto Manufacturers",       "country": "United States", "description": "Tesla designs, develops, manufactures, and sells electric vehicles, energy generation and storage systems, and related services."},
    "GME":  {"name": "GameStop Corp.",                "sector": "Consumer Cyclical",  "industry": "Specialty Retail",         "country": "United States", "description": "GameStop is a video game, consumer electronics, and gaming merchandise retailer."},
    "AAPL": {"name": "Apple Inc.",                    "sector": "Technology",         "industry": "Consumer Electronics",     "country": "United States", "description": "Apple designs, manufactures, and markets smartphones, personal computers, tablets, wearables, and accessories worldwide."},
    "AMZN": {"name": "Amazon.com, Inc.",              "sector": "Consumer Cyclical",  "industry": "Internet Retail",          "country": "United States", "description": "Amazon engages in retail, cloud computing (AWS), digital streaming, and artificial intelligence."},
    "MSFT": {"name": "Microsoft Corporation",         "sector": "Technology",         "industry": "Software - Infrastructure","country": "United States", "description": "Microsoft develops and supports software, services, devices, and solutions across productivity, cloud, and gaming."},
    "AMD":  {"name": "Advanced Micro Devices, Inc.",  "sector": "Technology",         "industry": "Semiconductors",           "country": "United States", "description": "AMD designs and markets microprocessors, GPUs, and related technology for consumer and enterprise markets."},
    "NVDA": {"name": "NVIDIA Corporation",            "sector": "Technology",         "industry": "Semiconductors",           "country": "United States", "description": "NVIDIA designs graphics processing units (GPUs) for gaming and professional markets, and system-on-chip units for mobile devices."},
    "NFLX": {"name": "Netflix, Inc.",                 "sector": "Communication Services", "industry": "Entertainment",        "country": "United States", "description": "Netflix is a subscription streaming service and production company offering a wide variety of TV series, documentaries, films, and mobile games."},
}


def fetch_stock_info(ticker: str) -> dict:
    """Return key metadata. Tries fast_info first, then full info, then hardcoded fallback."""
    meta = TICKER_META.get(ticker, {})
    result = {
        "ticker":      ticker,
        "name":        meta.get("name", ticker),
        "sector":      meta.get("sector", "N/A"),
        "industry":    meta.get("industry", "N/A"),
        "country":     meta.get("country", "N/A"),
        "market_cap":  None,
        "pe_ratio":    None,
        "52w_high":    None,
        "52w_low":     None,
        "description": meta.get("description", ""),
    }
    try:
        stock = yf.Ticker(ticker)
        fi = stock.fast_info
        result["market_cap"] = getattr(fi, "market_cap", None)
        result["52w_high"]   = getattr(fi, "year_high", None)
        result["52w_low"]    = getattr(fi, "year_low", None)
    except Exception:
        pass
    try:
        info = yf.Ticker(ticker).info
        if info:
            result["pe_ratio"]    = info.get("trailingPE", result["pe_ratio"])
            result["market_cap"]  = info.get("marketCap",  result["market_cap"])
            result["52w_high"]    = info.get("fiftyTwoWeekHigh", result["52w_high"])
            result["52w_low"]     = info.get("fiftyTwoWeekLow",  result["52w_low"])
            if info.get("longName"):
                result["name"]    = info["longName"]
            if info.get("sector"):
                result["sector"]  = info["sector"]
            if info.get("industry"):
                result["industry"] = info["industry"]
            if info.get("longBusinessSummary"):
                result["description"] = info["longBusinessSummary"][:500]
    except Exception:
        pass
    return result


def scrape_revenue(ticker: str) -> pd.DataFrame:
    """Scrape quarterly revenue from IBM's hosted pages (TSLA / GME)."""
    url = REVENUE_URLS.get(ticker)
    if not url:
        return pd.DataFrame(columns=["Date", "Revenue"])

    response = requests.get(url, timeout=15)
    soup     = BeautifulSoup(response.text, "html.parser")

    # Pick the correct table index per ticker
    table_index = 1 if ticker == "GME" else 0
    tables = soup.find_all("tbody")
    if not tables:
        return pd.DataFrame(columns=["Date", "Revenue"])

    rows = []
    for tr in tables[table_index].find_all("tr"):
        cols = tr.find_all("td")
        if len(cols) >= 2:
            date    = cols[0].text.strip()
            revenue = re.sub(r"[$,]", "", cols[1].text.strip())
            if date and revenue:
                rows.append({"Date": date, "Revenue": revenue})

    df = pd.DataFrame(rows)
    if df.empty:
        return df
    df["Revenue"] = pd.to_numeric(df["Revenue"], errors="coerce")
    df.dropna(inplace=True)
    return df


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/health")
def health():
    return jsonify({"status": "ok", "supported_tickers": SUPPORTED_TICKERS})


@app.route("/api/stock/<ticker>/info")
def stock_info(ticker):
    """
    GET /api/stock/TSLA/info
    Returns company metadata from yfinance.
    """
    ticker = ticker.upper()
    if ticker not in SUPPORTED_TICKERS:
        return jsonify({"error": f"Ticker {ticker} not supported"}), 400
    try:
        data = fetch_stock_info(ticker)
        return jsonify(data)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/stock/<ticker>/history")
def stock_history(ticker):
    """
    GET /api/stock/TSLA/history?period=1y
    Returns OHLCV price history. period: 1mo, 3mo, 6mo, 1y, 2y, 5y, max
    """
    ticker = ticker.upper()
    period = request.args.get("period", "2y")
    if ticker not in SUPPORTED_TICKERS:
        return jsonify({"error": f"Ticker {ticker} not supported"}), 400
    try:
        df = fetch_stock_history(ticker, period)
        return jsonify({
            "ticker":  ticker,
            "period":  period,
            "records": len(df),
            "data":    df.to_dict(orient="records"),
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/stock/<ticker>/revenue")
def stock_revenue(ticker):
    """
    GET /api/stock/TSLA/revenue
    Returns scraped quarterly revenue data (TSLA and GME only).
    """
    ticker = ticker.upper()
    if ticker not in REVENUE_URLS:
        return jsonify({"error": f"Revenue data only available for: {list(REVENUE_URLS.keys())}"}), 400
    try:
        df = scrape_revenue(ticker)
        return jsonify({
            "ticker":  ticker,
            "source":  "web_scraping",
            "records": len(df),
            "data":    df.to_dict(orient="records"),
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/stock/<ticker>/summary")
def stock_summary(ticker):
    """
    GET /api/stock/TSLA/summary
    Combined endpoint: price stats + revenue (where available).
    Used by the dashboard KPI cards.
    """
    ticker = ticker.upper()
    if ticker not in SUPPORTED_TICKERS:
        return jsonify({"error": f"Ticker {ticker} not supported"}), 400
    try:
        df   = fetch_stock_history(ticker, "1y")
        info = fetch_stock_info(ticker)

        latest_close  = df["Close"].iloc[-1]  if not df.empty else None
        prev_close    = df["Close"].iloc[-2]  if len(df) > 1 else latest_close
        change_pct    = round((latest_close - prev_close) / prev_close * 100, 2) if prev_close else 0
        high_1y       = df["Close"].max()
        low_1y        = df["Close"].min()
        avg_volume    = int(df["Volume"].mean()) if not df.empty else 0

        return jsonify({
            "ticker":       ticker,
            "name":         info["name"],
            "sector":       info["sector"],
            "latest_close": round(float(latest_close), 2),
            "change_pct":   change_pct,
            "high_1y":      round(float(high_1y), 2),
            "low_1y":       round(float(low_1y), 2),
            "avg_volume":   avg_volume,
            "market_cap":   info["market_cap"],
            "pe_ratio":     info["pe_ratio"],
            "52w_high":     round(float(high_1y), 2),   # derived from history — always available
            "52w_low":      round(float(low_1y), 2),    # derived from history — always available
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/compare")
def compare():
    """
    GET /api/compare?tickers=TSLA,AAPL,MSFT&period=1y
    Returns normalised closing prices (base 100) for multi-stock comparison.
    """
    raw     = request.args.get("tickers", "TSLA,AAPL")
    period  = request.args.get("period", "1y")
    tickers = [t.strip().upper() for t in raw.split(",") if t.strip().upper() in SUPPORTED_TICKERS]

    if not tickers:
        return jsonify({"error": "No valid tickers provided"}), 400

    result = {}
    for t in tickers:
        df = fetch_stock_history(t, period)
        if df.empty:
            continue
        base = df["Close"].iloc[0]
        result[t] = [
            {"date": row["Date"], "normalised": round(row["Close"] / base * 100, 2)}
            for _, row in df.iterrows()
        ]

    return jsonify({"period": period, "tickers": tickers, "data": result})


if __name__ == "__main__":
    app.run(debug=True, port=5000)
