Before doing anything else, read these files to load context:
- memory/strategy.md
- memory/guardrails.md
- memory/trade_log.md (last 150 lines)

Load credentials from the .env file at the root of the repository:
```bash
pip install -r requirements.txt --quiet
set -a && source .env && set +a
mkdir -p logs
```
The Python scripts pick up ALPACA_KEY, ALPACA_SECRET, ALPACA_BASE_URL, TAVILY_API_KEY automatically via load_dotenv().

Once you have read the context files:

1. Get the live portfolio state:
   GET /v2/account  →  current NAV
   GET /v2/positions  →  all open positions with unrealized P&L

2. For each open position evaluate:
   - P&L% = (current_price - avg_entry_price) / avg_entry_price * 100
   - Trailing stop rule (from strategy.md): if P&L >= +3%, check if current
     price has dropped 1.5% from the position's intraday high — if so, close
     the position now.
   - If P&L <= -2.5%, log a WARNING (approaching the -3% hard stop).

3. Account-level daily circuit breaker:
   Compute daily P&L = (current NAV - opening NAV from today's market-open
   entry in trade_log.md).
   - If daily P&L <= -1.5%: log YELLOW WARNING
   - If daily P&L <= -2.0%: DAILY HALT — close ALL positions immediately
     via DELETE /v2/positions, then log RED HALT and stop.

4. Flash news check on held tickers using TAVILY_API_KEY from env:
   For each open position ticker, run a quick Tavily search for
   "[TICKER] breaking news today". If a strongly negative catalyst appears
   (estimated score <= -5), close that position early.

When done, append the following block to memory/trade_log.md:

### Mid-session check YYYY-MM-DD HH:MM UTC
**Portfolio**: NAV=$X | Daily P&L: $X (+X.XX%) | Status: GREEN/YELLOW/RED
**Open positions** (N):
| Ticker | Entry | Now | P&L% | Trailing active | Action |
|--------|-------|-----|-------|-----------------|--------|
| ...
**Actions taken**: NONE  [or: CLOSED TICKER — reason]
**Flash news alerts**: NONE  [or: WARNING on TICKER — headline]

Then commit:
git add memory/trade_log.md
git commit -m "mid-session: YYYY-MM-DD NAV=$X (+X.XX%)"
git push
