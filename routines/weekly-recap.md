Before doing anything else, read these files to load context:
- memory/strategy.md
- memory/guardrails.md
- memory/trade_log.md (full file)

Load credentials from the .env file at the root of the repository:
```bash
pip install -r requirements.txt --quiet
set -a && source .env && set +a
mkdir -p logs memory/weekly_reports
```
The Python scripts pick up ALPACA_KEY, ALPACA_SECRET, ALPACA_BASE_URL, TAVILY_API_KEY automatically via load_dotenv().

Once you have read the context files:

1. Determine the current ISO week number and date range:
   python -c "from datetime import date, timedelta; today=date.today(); mon=today-timedelta(days=today.weekday()); print(f'Week {today.isocalendar()[1]}: {mon} to {today}')"

2. From memory/trade_log.md, extract all entries from Monday to Friday of
   the current week: all Pre-market scan, Market open, Mid-session check,
   and Day close sections.

3. Compute weekly statistics:
   - Total P&L ($) and (%) across all trading days
   - Win rate = winning days / total trading days
   - Best trade = highest single-position gain this week
   - Worst trade = largest single-position loss this week
   - Total fills across the week
   - Average daily P&L
   - Max intraday drawdown (worst daily loss recorded)
   - Most traded ticker
   - Top catalyst that led to a winning trade
   - Sharpe estimate = (mean daily return / std daily return) * sqrt(252)
     (only if at least 3 days of data available)

4. Fetch the closing NAV for the week snapshot:
   GET /v2/account  (using credentials from .env via sourced env)

When done:

Create a new branch for the weekly report:
```bash
WEEK=$(python -c "from datetime import date; print(f\"W{date.today().isocalendar()[1]:02d}\")")
YEAR=$(date +%Y)
git checkout -b weekly-recap/$YEAR-$WEEK
```

Write the full report to memory/weekly_reports/$YEAR-$WEEK.md:

# Weekly Report $YEAR-$WEEK (Mon DD MMM — Fri DD MMM)

## Performance Summary
| Metric | Value |
|--------|-------|
| Weekly P&L | $X (+X.XX%) |
| Trading days | N/5 |
| Win rate | XX% |
| Total trades | N |
| Best trade | TICKER +X.XX% |
| Worst trade | TICKER -X.XX% |
| Avg daily P&L | $X |
| Max drawdown | -X.XX% |
| Sharpe (annualized) | X.XX |
| Closing NAV | $X |

## Daily Breakdown
| Day | Trades | P&L | P&L% | Status |
|-----|--------|-----|-------|--------|
| Mon | N | $X | +X% | WIN/LOSS |
| Tue | N | $X | +X% | WIN/LOSS |
| Wed | N | $X | +X% | WIN/LOSS |
| Thu | N | $X | +X% | WIN/LOSS |
| Fri | N | $X | +X% | WIN/LOSS |

## Top Catalysts This Week
1. [Ticker] — [catalyst summary] — resulted in [outcome]
2. ...

## Notable Events
- [Any circuit breakers triggered, HALT days, anomalies]

## Strategy Notes
- [What worked well this week based on strategy.md rules]
- [What to watch next week]

## Guardrail Status
- Monthly drawdown to date: X.XX%
- Monthly target progress: X.XX% of +5% target
- Capital at risk next week: within limits / adjust if needed

Also append a one-line summary to memory/trade_log.md:
### Weekly recap $YEAR-$WEEK — P&L: $X (+X.XX%) | Win rate: XX% | Sharpe: X.XX

Then commit and push the branch:
```bash
git add memory/weekly_reports/
git add memory/trade_log.md
git commit -m "weekly-recap: $YEAR-$WEEK P&L +X.XX% | win-rate XX%"
git push -u origin weekly-recap/$YEAR-$WEEK
```
