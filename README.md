# Stock Research Agent

An LLM-powered equity research agent. Ask it a question about a stock and it decides which data tools to call, gathers real market data, and returns a structured report with a rating, key points, and risks, citing only numbers retrieved from its tools.

## Example

```
$ python main.py "Give me a full analysis of NVDA"

Thinking...
  -> get_price_history({"ticker": "NVDA", "period": "1y"})
  -> get_fundamentals({"ticker": "NVDA"})

## Summary
NVDA screens as a strong business in an uptrend. Its price is above both
its 50-day and 200-day moving averages, and profitability and growth are
exceptional. The main concerns are its high volatility and a steep
price-to-book multiple, so I rate it a Buy with Medium confidence.

## Rating
Buy, confidence Medium

## Key Points
- Trend is positive: the latest close of $230.48 is above the 50-day MA
  of $221.25, which is above the 200-day MA of $201.60
- Explosive growth: revenue growth is 105.9% and earnings growth is 127.8%
- Strong balance sheet: debt-to-equity is 0.17
...
```

## How it works

1. The user's question is sent to the LLM along with tool schemas.
2. The LLM decides which tools to call, e.g. `get_fundamentals("NVDA")`.
3. The agent executes the tools and returns the results to the LLM.
4. The loop repeats until the LLM writes a final report.

The system prompt restricts the model to citing only numbers returned by tools, which reduces hallucinated figures.

## Tools

| Tool | Data | Source |
|------|------|--------|
| `get_price_history` | Return, 50/200-day MAs, volatility, max drawdown | yfinance |
| `get_fundamentals` | P/E, margins, growth, ROE, debt-to-equity, free cash flow | yfinance |

## Lessons Learned

**Data interpretation bug:** yfinance returns debt-to-equity as a percentage (16.97 means 0.17x). In early runs the agent cited the raw number correctly but interpreted it as dangerously high leverage. Fixed by normalizing units in the tool layer, so the LLM only receives unambiguous values. Takeaway: an agent can quote numbers accurately and still reason about them incorrectly, so evaluation needs to check interpretation, not just whether numbers match the source.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env             # add your Anthropic API key
python main.py "Give me a full analysis of NVDA"
```

## Project Structure

| File | Purpose |
|------|---------|
| `tools.py` | Data tools and the schemas the LLM sees |
| `agent.py` | Tool-use loop and system prompt |
| `main.py` | Command-line entry point |

## Tech Stack

Python, Anthropic Claude API (tool calling), yfinance, pandas

## Roadmap

- [x] Phase 1: Agent loop with price and fundamentals tools
- [ ] Phase 2: News tool, peer comparison, structured JSON reports
- [ ] Phase 3: SEC EDGAR filings with retrieval (RAG)
- [ ] Phase 4: Streamlit dashboard, pick logging, forward performance vs. SPY
- [ ] Phase 5: Evaluation (fact verification, tools vs. no-tools comparison)

## Disclaimer

For educational purposes only. Not financial advice.