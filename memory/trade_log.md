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

### Market open 2026-04-23 12:47 UTC
**Account**: NAV=$100,000 | Cash=$100,000 | Positions before=0
**Orders placed**: 0 bracket orders — EXECUTION SKIPPED

| Ticker | Qty | ~Entry | Stop (-3%) | TP (+6%) | Deployed |
|--------|-----|--------|------------|----------|---------|
| — | — | — | — | — | — |

**Total deployed**: $0 (0.0% of NAV)
**Skipped**: ALL — (1) Alpaca clock reports `is_open=false` at 08:47 ET (next_open 2026-04-23T09:30-04:00); routine fired ~43 min before NYSE open. (2) No "Pre-market scan" section exists in trade_log.md for 2026-04-23 — research_agent.py has not produced a watchlist for today, so there are no BUY candidates to execute. Stopped per runbook step 2 (market not live) and step 1 (no candidates). No account changes; circuit breakers not triggered.
