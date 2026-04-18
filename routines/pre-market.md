Before doing anything else, read these files to load context:
- memory/strategy.md
- memory/guardrails.md
- memory/trade_log.md (last 80 lines)

Load credentials from the .env file at the root of the repository:
```bash
pip install -r requirements.txt --quiet
set -a && source .env && set +a
mkdir -p logs
```
The Python scripts pick up TAVILY_API_KEY, ALPACA_KEY, ALPACA_SECRET, ALPACA_BASE_URL automatically via load_dotenv().

Once you have read the context files:

1. Check if today is a trading day by calling the Alpaca clock endpoint:
   GET https://paper-api.alpaca.markets/v2/clock
   (use ALPACA_KEY and ALPACA_SECRET from env). If next_open is more than 10
   hours away, this is a market holiday — log one line in memory/trade_log.md
   and stop.

2. Run the pre-market research scan:
   cd src && python research_agent.py
   The script reads TAVILY_API_KEY from env automatically.

3. Read the output file logs/research_YYYY-MM-DD.json (today's date).
   Extract: tickers with score >= 5.0 (BUY candidates), tickers with
   score <= -5.0 (avoid today), and the top catalyst headlines.

4. Cross-check results against the rules in memory/guardrails.md (sector
   concentration, minimum volume, circuit breaker conditions).

When done, append the following block to memory/trade_log.md:

### Pre-market scan YYYY-MM-DD HH:MM UTC
**Market status**: OPEN
**Research**: N tickers scanned
**BUY candidates** (score >= 5.0): TICKER +X.X, ...
**AVOID today** (score <= -5.0): TICKER -X.X, ...
**Top catalysts**: [1-2 sentence summary]
**Circuit breakers**: NONE  [or: WARNING — describe]

Then commit:
git add memory/trade_log.md
git commit -m "pre-market: scan YYYY-MM-DD — N opportunities"
git push
