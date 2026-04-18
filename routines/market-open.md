Before doing anything else, read these files to load context:
- memory/strategy.md
- memory/guardrails.md
- memory/trade_log.md (last 120 lines)

Load credentials from the .env file at the root of the repository:
```bash
pip install -r requirements.txt --quiet
set -a && source .env && set +a
mkdir -p logs
```
The Python scripts pick up ALPACA_KEY, ALPACA_SECRET, ALPACA_BASE_URL, TAVILY_API_KEY automatically via load_dotenv().

Once you have read the context files:

1. From trade_log.md, extract today's "Pre-market scan" section and get the
   BUY candidates list. If there is a CIRCUIT BREAKER or WARNING flag for
   today, stop immediately and log the reason.

2. Verify the market is live:
   GET https://paper-api.alpaca.markets/v2/clock
   If is_open is false, log "Market not open at execution time" and stop.

3. Check current account state:
   GET /v2/account  →  portfolio_value, cash
   GET /v2/positions  →  current open positions
   If open positions >= 10 or deployed capital >= 50% of portfolio_value,
   skip new entries and log the reason.

4. Execute orders based on today's watchlist:
   cd src && python trading_engine.py open
   The script reads all credentials from env automatically.

5. Read logs/trading.log to verify which orders were placed and note any
   rejections.

When done, append the following block to memory/trade_log.md:

### Market open YYYY-MM-DD HH:MM UTC
**Account**: NAV=$X | Cash=$X | Positions before=N
**Orders placed**: N bracket orders
| Ticker | Qty | ~Entry | Stop (-3%) | TP (+6%) | Deployed |
|--------|-----|--------|------------|----------|----------|
| ...
**Total deployed**: $X (X.X% of NAV)
**Skipped**: [ticker — reason] or NONE

Then commit:
git add memory/trade_log.md
git commit -m "market-open: N orders YYYY-MM-DD"
git push
