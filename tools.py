"""
Tools the agent can call. Each tool returns a small, summarized dict
(not raw data) so the LLM gets the key facts without wasting tokens.
"""

import math
import yfinance as yf


def get_price_history(ticker: str, period: str = "1y") -> dict:
    """Summary stats of recent price action for a ticker."""
    hist = yf.Ticker(ticker).history(period=period)
    if hist.empty:
        return {"error": f"No price data found for '{ticker}'. Check the symbol."}

    close = hist["Close"]
    daily_returns = close.pct_change().dropna()

    def moving_avg(n):
        return round(float(close.tail(n).mean()), 2) if len(close) >= n else None

    drawdown = close / close.cummax() - 1

    return {
        "ticker": ticker.upper(),
        "period": period,
        "start_date": str(close.index[0].date()),
        "end_date": str(close.index[-1].date()),
        "latest_close": round(float(close.iloc[-1]), 2),
        "period_return_pct": round(float((close.iloc[-1] / close.iloc[0] - 1) * 100), 2),
        "period_high": round(float(close.max()), 2),
        "period_low": round(float(close.min()), 2),
        "ma_50": moving_avg(50),
        "ma_200": moving_avg(200),
        "annualized_volatility_pct": round(float(daily_returns.std() * math.sqrt(252) * 100), 2),
        "max_drawdown_pct": round(float(drawdown.min() * 100), 2),
    }


def get_fundamentals(ticker: str) -> dict:
    """Key valuation, profitability, growth, and balance sheet metrics."""
    info = yf.Ticker(ticker).info
    if not info or info.get("longName") is None and info.get("shortName") is None:
        return {"error": f"No fundamentals found for '{ticker}'. Check the symbol."}

    def pct(key):
        val = info.get(key)
        return round(val * 100, 2) if isinstance(val, (int, float)) else None

    def num(key, digits=2):
        val = info.get(key)
        return round(val, digits) if isinstance(val, (int, float)) else None

    return {
        "ticker": ticker.upper(),
        "name": info.get("longName") or info.get("shortName"),
        "sector": info.get("sector"),
        "industry": info.get("industry"),
        "market_cap": info.get("marketCap"),
        "trailing_pe": num("trailingPE"),
        "forward_pe": num("forwardPE"),
        "price_to_book": num("priceToBook"),
        "profit_margin_pct": pct("profitMargins"),
        "operating_margin_pct": pct("operatingMargins"),
        "revenue_growth_pct": pct("revenueGrowth"),
        "earnings_growth_pct": pct("earningsGrowth"),
        "return_on_equity_pct": pct("returnOnEquity"),
        "debt_to_equity_ratio": round(info["debtToEquity"] / 100, 2) if isinstance(info.get("debtToEquity"), (int, float)) else None,
        "free_cash_flow": info.get("freeCashflow"),
    }


# Schemas the LLM sees. The descriptions matter: they're how the
# model decides which tool to call and when.
TOOL_SCHEMAS = [
    {
        "name": "get_price_history",
        "description": (
            "Get summary statistics of a stock's recent price action: latest close, "
            "return over the period, high/low, 50 and 200 day moving averages, "
            "annualized volatility, and max drawdown. Use for questions about trend, "
            "momentum, or risk."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "ticker": {"type": "string", "description": "Stock symbol, e.g. AAPL"},
                "period": {
                    "type": "string",
                    "enum": ["1mo", "3mo", "6mo", "1y", "2y", "5y"],
                    "description": "Lookback window. Default 1y.",
                },
            },
            "required": ["ticker"],
        },
    },
    {
        "name": "get_fundamentals",
        "description": (
            "Get a company's fundamentals: valuation (P/E, P/B), margins, revenue and "
            "earnings growth, return on equity, debt to equity, and free cash flow. "
            "Use for questions about valuation, profitability, or financial health."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "ticker": {"type": "string", "description": "Stock symbol, e.g. AAPL"},
            },
            "required": ["ticker"],
        },
    },
]

TOOL_FUNCTIONS = {
    "get_price_history": get_price_history,
    "get_fundamentals": get_fundamentals,
}
