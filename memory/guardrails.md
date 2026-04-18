# Risk Guardrails — Alpha Trader Opus

## Hard Limits (Non-Negotiable)

| Rule | Limit | Action if Breached |
|------|-------|-------------------|
| Max position size | 5% of portfolio | Reject order |
| Max simultaneous positions | 10 | Block new entries |
| Max portfolio deployment | 50% | Block new entries |
| Daily loss limit | −2% portfolio | Halt trading for the day |
| Weekly loss limit | −4% portfolio | Halt trading, alert user |
| Monthly drawdown | −8% portfolio | Full stop, manual review required |
| Single trade stop loss | −3% from entry | Auto-exit |

## Asset Restrictions
- **Allowed**: S&P 500 equities, ETFs (SPY, QQQ, IWM, sector ETFs)
- **Forbidden**: Options, futures, CFDs, crypto, forex, penny stocks (<$5)
- **Forbidden**: Leveraged/inverse ETFs (2x, 3x)
- **Forbidden**: Stocks with average daily volume < 500k shares (liquidity risk)

## Order Restrictions
- **Allowed order types**: Market orders at open, limit orders within 0.5% of bid/ask
- **Forbidden**: Short selling, margin usage, after-hours trading
- **Max order size**: min(5% portfolio, $10,000) — whichever is smaller
- **Slippage tolerance**: Reject if estimated slippage > 0.3%

## Concentration Rules
- Max 20% in any single sector
- Max 30% in tech stocks combined
- No single stock > 5% of portfolio

## Circuit Breakers
1. **VIX > 30**: Reduce all position sizes by 50%, no new entries
2. **VIX > 40**: Exit all positions, cash only until VIX < 30
3. **Market down > 1.5% pre-open**: Skip market-open execution, wait for stabilization
4. **API errors > 3 consecutive**: Halt all orders, alert user

## Compliance
- Paper trading only until 30-day live simulation completes with positive Sharpe
- All trades logged to `memory/trade_log.md` with timestamp, rationale, and P&L
- No trades based solely on social media signals without corroborating news source
