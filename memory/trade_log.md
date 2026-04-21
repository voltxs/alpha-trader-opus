# Trade Log — Alpha Trader Opus

## Format
Each entry follows this structure:
```
## [DATE] [TICKER] — [LONG/SHORT]
- Entry: $XX.XX @ HH:MM ET
- Exit: $XX.XX @ HH:MM ET
- P&L: $XX.XX (+X.XX%)
- Catalyst: [source + summary]
- Catalyst Score: X/10
- Exit Reason: [TP / SL / Time Stop / Trailing Stop]
- Notes: [any manual observations]
```

---

## Performance Summary

| Period | Trades | Win Rate | Net P&L | Max Drawdown | Sharpe |
|--------|--------|----------|---------|-------------|--------|
| Inception | 0 | — | $0.00 | 0.00% | — |

---

## Trade History

*No trades recorded yet. Bot initialized on 2026-04-18.*

---

## Daily P&L Tracker

| Date | Starting NAV | Ending NAV | Daily P&L | Daily % | Notes |
|------|-------------|-----------|-----------|---------|-------|
| 2026-04-18 | — | — | — | — | Initialization |

---

### Market open 2026-04-21 12:40 UTC
**Account**: NAV=$100,000 | Cash=$100,000 | Positions before=0
**Orders placed**: 0 bracket orders
**Skipped**: ALL — market is closed (is_open=false, next_open 2026-04-21T09:30:00-04:00; routine fired ~50 min before open). Also no "Pre-market scan" section exists in trade_log.md for 2026-04-21, so no BUY candidates available even if the market were open. No circuit breaker flagged; halting per guardrails routine.
**Total deployed**: $0 (0.0% of NAV)
