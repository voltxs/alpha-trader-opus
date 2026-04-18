# Trading Thesis — Alpha Trader Opus

## Universe
- **Focus**: S&P 500 constituents (SPY, QQQ, and top 100 large-cap equities)
- **Asset classes**: Equities only — no options, no futures, no crypto
- **Exchange**: US markets via Alpaca Paper Trading (upgrade to live when validated)

## Core Strategy: News-Driven Momentum

### Signal Generation
1. **Pre-market scan** (06:00 ET): Tavily searches for earnings surprises, analyst upgrades/downgrades, macro catalysts, sector rotation signals
2. **Catalyst scoring**: Each ticker receives a score (−10 to +10) based on sentiment, source credibility, and recency
3. **Momentum confirmation**: Only trade tickers with positive price momentum (price > 20-day SMA) aligned with catalyst direction

### Entry Rules
- Long only (no short selling in initial phase)
- Entry at market open (08:30 ET) if catalyst score ≥ +5
- Position sizing: Kelly fraction capped at 5% of portfolio per position
- Maximum 10 simultaneous open positions → max 50% portfolio deployed

### Exit Rules
- **Stop loss**: −3% from entry (hard stop)
- **Take profit**: +6% from entry (2:1 R/R minimum)
- **Time stop**: Exit at market close (15:00 ET) if neither TP nor SL hit (day-trading mode)
- **Trailing stop**: Activate at +3%, trail at 1.5%

### Research Keywords (Tavily)
- Earnings beat/miss, revenue surprise, guidance raise/cut
- Analyst upgrade/downgrade, price target increase
- FDA approval, product launch, merger/acquisition
- Macro: Fed decision, CPI, jobs report impact on sector

## Performance Targets
- **Monthly target**: +3% to +5% net of fees
- **Max monthly drawdown**: −5%
- **Win rate target**: ≥ 55%
- **Sharpe ratio target**: > 1.5 annualized

## Review Cadence
- Daily: Automated performance log
- Weekly: Manual strategy review (Fridays 16:00 ET)
- Monthly: Full backtest reconciliation
