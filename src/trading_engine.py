"""
Trading Engine — executes orders via Alpaca based on research agent output.
Runs at market open (08:30 ET) and closes positions at market close (15:00 ET).
"""

import os
import json
import logging
import time
from datetime import datetime, date
from pathlib import Path
from dotenv import load_dotenv
import alpaca_trade_api as tradeapi
from alpaca_trade_api.rest import APIError

from research_agent import get_todays_watchlist

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler("logs/trading.log"),
        logging.StreamHandler(),
    ],
)
log = logging.getLogger(__name__)

# ── Alpaca config ────────────────────────────────────────────────────────────
ALPACA_KEY    = os.getenv("ALPACA_KEY")
ALPACA_SECRET = os.getenv("ALPACA_SECRET")
ALPACA_BASE   = os.getenv("ALPACA_BASE_URL", "https://paper-api.alpaca.markets/v2")

# ── Risk parameters (mirror guardrails.md) ───────────────────────────────────
MAX_POSITION_PCT    = 0.05   # 5% of portfolio per position
MAX_POSITIONS       = 10     # concurrent open positions
MAX_DEPLOYMENT      = 0.50   # never deploy > 50% of portfolio
STOP_LOSS_PCT       = 0.03   # 3% hard stop
TAKE_PROFIT_PCT     = 0.06   # 6% take profit
TRAILING_TRIGGER    = 0.03   # activate trailing at +3%
TRAILING_OFFSET     = 0.015  # trail 1.5% below peak
MIN_CATALYST_SCORE  = 5.0    # minimum score to enter
MIN_AVG_VOLUME      = 500_000

# ── VIX circuit-breaker thresholds ───────────────────────────────────────────
VIX_REDUCE_THRESHOLD = 30.0
VIX_HALT_THRESHOLD   = 40.0


def get_api() -> tradeapi.REST:
    if not ALPACA_KEY or not ALPACA_SECRET:
        raise RuntimeError("ALPACA_KEY / ALPACA_SECRET not set in environment")
    return tradeapi.REST(ALPACA_KEY, ALPACA_SECRET, ALPACA_BASE, api_version="v2")


def get_portfolio_value(api: tradeapi.REST) -> float:
    account = api.get_account()
    return float(account.portfolio_value)


def get_open_positions(api: tradeapi.REST) -> dict[str, dict]:
    positions = api.list_positions()
    return {p.symbol: {"qty": float(p.qty), "avg_entry": float(p.avg_entry_price)} for p in positions}


def check_vix(api: tradeapi.REST) -> float:
    """Return current VIX level. Falls back to 0 if unavailable."""
    try:
        bars = api.get_bars("VIXY", "1Day", limit=1).df
        return float(bars["close"].iloc[-1]) if not bars.empty else 0.0
    except Exception:
        return 0.0


def calculate_position_size(portfolio_value: float, price: float, vix: float) -> int:
    """Return share quantity respecting guardrails."""
    pct = MAX_POSITION_PCT
    if vix >= VIX_REDUCE_THRESHOLD:
        pct *= 0.5
        log.warning("VIX=%.1f — position size halved", vix)
    dollar_size = min(portfolio_value * pct, 10_000)
    qty = int(dollar_size / price)
    return max(0, qty)


def place_bracket_order(api: tradeapi.REST, symbol: str, qty: int, entry_price: float) -> str | None:
    """Submit a bracket order (market entry + OCA stop/TP legs)."""
    stop_price  = round(entry_price * (1 - STOP_LOSS_PCT), 2)
    limit_price = round(entry_price * (1 + TAKE_PROFIT_PCT), 2)
    try:
        order = api.submit_order(
            symbol=symbol,
            qty=qty,
            side="buy",
            type="market",
            time_in_force="day",
            order_class="bracket",
            stop_loss={"stop_price": stop_price},
            take_profit={"limit_price": limit_price},
        )
        log.info("ORDER PLACED  %-8s  qty=%d  stop=%.2f  tp=%.2f  id=%s",
                 symbol, qty, stop_price, limit_price, order.id)
        return order.id
    except APIError as exc:
        log.error("Order failed for %s: %s", symbol, exc)
        return None


def close_all_positions(api: tradeapi.REST) -> None:
    """Market-close routine: liquidate all open positions."""
    positions = api.list_positions()
    if not positions:
        log.info("No open positions to close")
        return
    for p in positions:
        try:
            api.close_position(p.symbol)
            log.info("CLOSED  %-8s  qty=%s", p.symbol, p.qty)
        except APIError as exc:
            log.error("Failed to close %s: %s", p.symbol, exc)


def log_daily_performance(api: tradeapi.REST) -> dict:
    """Collect and log daily P&L stats."""
    account  = api.get_account()
    nav      = float(account.portfolio_value)
    cash     = float(account.cash)
    equity   = float(account.equity)
    today    = date.today().isoformat()

    activities = api.get_activities(activity_types="FILL", date=today)
    trades = []
    for a in activities:
        trades.append({
            "symbol": a.symbol,
            "side": a.side,
            "qty": float(a.qty),
            "price": float(a.price),
            "time": str(a.transaction_time),
        })

    report = {
        "date": today,
        "nav": nav,
        "cash": cash,
        "equity": equity,
        "trades_today": len(trades),
        "fills": trades,
    }

    Path("logs").mkdir(exist_ok=True)
    with open(f"logs/perf_{today}.json", "w") as f:
        json.dump(report, f, indent=2)

    log.info("Daily report — NAV=%.2f  cash=%.2f  trades=%d", nav, cash, len(trades))
    _append_to_trade_log(trades, today)
    return report


def _append_to_trade_log(trades: list[dict], today: str) -> None:
    """Append fill summaries to memory/trade_log.md."""
    if not trades:
        return
    trade_log_path = Path("memory/trade_log.md")
    with trade_log_path.open("a") as f:
        f.write(f"\n### Fills {today}\n")
        for t in trades:
            f.write(f"- {t['side'].upper()} {t['qty']} {t['symbol']} @ ${t['price']:.2f}  ({t['time']})\n")


# ── Main entry points (called by scheduler) ─────────────────────────────────

def run_market_open() -> None:
    """08:30 ET — execute entries based on today's research."""
    api = get_api()
    vix = check_vix(api)
    log.info("Market open routine — VIX=%.1f", vix)

    if vix >= VIX_HALT_THRESHOLD:
        log.warning("VIX=%.1f >= %.0f — trading HALTED", vix, VIX_HALT_THRESHOLD)
        return

    portfolio_value = get_portfolio_value(api)
    open_positions  = get_open_positions(api)
    deployed_value  = sum(
        pos["qty"] * pos["avg_entry"] for pos in open_positions.values()
    )
    deployed_pct = deployed_value / portfolio_value if portfolio_value else 0

    if len(open_positions) >= MAX_POSITIONS:
        log.info("Max positions (%d) reached — skipping new entries", MAX_POSITIONS)
        return

    if deployed_pct >= MAX_DEPLOYMENT:
        log.info("Max deployment (%.0f%%) reached — skipping", MAX_DEPLOYMENT * 100)
        return

    watchlist = get_todays_watchlist(min_score=MIN_CATALYST_SCORE)
    log.info("Watchlist has %d high-conviction tickers", len(watchlist))

    orders_placed = 0
    for opportunity in watchlist:
        symbol = opportunity["ticker"]
        score  = opportunity["score"]

        if symbol in open_positions:
            log.debug("Already in %s — skip", symbol)
            continue
        if len(open_positions) + orders_placed >= MAX_POSITIONS:
            break
        if deployed_pct >= MAX_DEPLOYMENT:
            break

        try:
            bars = api.get_bars(symbol, "1Day", limit=1).df
            if bars.empty:
                continue
            price = float(bars["close"].iloc[-1])
        except Exception as exc:
            log.warning("Could not get price for %s: %s", symbol, exc)
            continue

        qty = calculate_position_size(portfolio_value, price, vix)
        if qty == 0:
            log.debug("Position size 0 for %s — skip", symbol)
            continue

        order_id = place_bracket_order(api, symbol, qty, price)
        if order_id:
            orders_placed += 1
            deployed_pct += (qty * price) / portfolio_value
            log.info("  [%d/%d]  %s  score=%+.1f  qty=%d  ~$%.0f",
                     orders_placed, MAX_POSITIONS, symbol, score, qty, qty * price)
        time.sleep(0.3)  # respect rate limits

    log.info("Market open complete — %d new orders placed", orders_placed)


def run_market_close() -> None:
    """15:00 ET — close all positions and generate daily report."""
    api = get_api()
    log.info("Market close routine — closing all positions")
    close_all_positions(api)
    time.sleep(2)
    log_daily_performance(api)


if __name__ == "__main__":
    import sys
    cmd = sys.argv[1] if len(sys.argv) > 1 else "open"
    if cmd == "open":
        run_market_open()
    elif cmd == "close":
        run_market_close()
    else:
        print("Usage: python trading_engine.py [open|close]")
