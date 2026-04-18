# Alpha Trader Opus — Claude Persistent Instructions

## Project Identity
This is an autonomous S&P 500 momentum trading bot. It uses Tavily for market research
and Alpaca for trade execution. All credentials are stored in `.env` (never in code).

## Scheduled Routines

| Routine | Time (ET) | Script | Description |
|---------|-----------|--------|-------------|
| pre-market | 06:00 | `python src/research_agent.py` | Tavily scan → `logs/research_YYYY-MM-DD.json` |
| market-open | 08:30 | `python src/trading_engine.py open` | Execute bracket orders from watchlist |
| market-close | 15:00 | `python src/trading_engine.py close` | Close all positions + daily P&L report |

## Key Files
- `memory/strategy.md` — Trading thesis, entry/exit rules, performance targets
- `memory/guardrails.md` — Hard risk limits, circuit breakers, forbidden instruments
- `memory/trade_log.md` — Append-only trade journal (auto-updated by trading_engine.py)
- `src/research_agent.py` — Tavily research, catalyst scoring, watchlist generation
- `src/trading_engine.py` — Alpaca order execution, bracket orders, position management

## Behavior Rules for Claude
1. **Always read guardrails.md before suggesting any code changes** that affect position sizing,
   order types, or risk parameters — never exceed the hard limits.
2. **Never hardcode credentials** — always load from `os.getenv()` / python-dotenv.
3. **Never trade real money** without explicit user confirmation that `ALPACA_BASE_URL` has been
   changed from paper to live and the user has acknowledged the switch.
4. **Append to trade_log.md, never overwrite** — it is the audit trail.
5. **When updating the watchlist or strategy**, also update `memory/strategy.md` to keep it
   in sync with the code.
6. **Log everything** — use the `logging` module, write to `logs/` directory.
7. **Circuit breakers take priority** — if VIX > 40 or daily loss > 2%, halt immediately.

## Development Workflow
```bash
# Install dependencies
pip install -r requirements.txt

# Run pre-market scan (anytime for testing)
python src/research_agent.py

# Test market-open logic (dry-run)
python src/trading_engine.py open

# Test market-close logic
python src/trading_engine.py close
```

## Environment Setup
```bash
cp .env.example .env
# Fill in actual API keys in .env
```

## Git Conventions
- Branch `main` is production
- Commit messages: `feat:`, `fix:`, `risk:`, `docs:` prefixes
- Never commit `.env` — it is in `.gitignore`
