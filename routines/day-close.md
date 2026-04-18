Before doing anything else, read these files to load context:
- memory/guardrails.md
- memory/trade_log.md (last 200 lines)

This gives you the full day picture: pre-market scan, orders placed,
mid-session status.

Load credentials from the .env file at the root of the repository:
```bash
pip install -r requirements.txt --quiet
set -a && source .env && set +a
mkdir -p logs
```
The Python scripts pick up ALPACA_KEY, ALPACA_SECRET, ALPACA_BASE_URL automatically via load_dotenv().

Once you have read the context files:

1. Get the final portfolio snapshot:
   GET /v2/account
   GET /v2/positions

2. Close all open positions (time-stop rule from strategy.md):
   cd src && python trading_engine.py close
   Wait 3 seconds, then verify via GET /v2/positions — should return [].
   If any remain, retry: DELETE /v2/positions.

3. Fetch today's fills:
   GET /v2/account/activities?activity_types=FILL

4. Compute daily P&L = final NAV minus the opening NAV recorded in today's
   market-open entry in trade_log.md.

5. Monthly drawdown guard: sum all "Daily P&L" entries for the current month
   in trade_log.md. If the total is <= -8% of the first-of-month NAV, append
   a MONTHLY HALT notice and note that all trading is suspended pending manual
   review.

When done, append the following block to memory/trade_log.md:

### Day close YYYY-MM-DD HH:MM UTC
**Final NAV**: $X | Opening NAV: $X
**Daily P&L**: $X (+X.XX%) — WIN / LOSS
**All fills**: BUY/SELL QTY TICKER @ $PRICE, ...
**Summary**: N winners / N losers | Win rate today: XX%
**MTD P&L**: $X (+X.XX%) | Running win rate: XX%
**Guardrail check**: PASS  [or: WARNING monthly drawdown at X%]

Also update the Daily P&L Tracker table and Performance Summary table in
memory/trade_log.md.

Then commit:
git add memory/trade_log.md
git commit -m "day-close: YYYY-MM-DD P&L +X.XX% | MTD +X.XX%"
git push
