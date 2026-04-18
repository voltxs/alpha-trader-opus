"""
Research Agent — extracts market catalysts via Tavily API.
Runs pre-market (06:00 ET) to build a scored watchlist for the trading engine.
"""

import os
import json
import logging
from datetime import datetime, date
from pathlib import Path
from dotenv import load_dotenv
from tavily import TavilyClient

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler("logs/research.log"),
        logging.StreamHandler(),
    ],
)
log = logging.getLogger(__name__)

TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")

# S&P 500 focus tickers (top 30 by liquidity — extend as needed)
WATCHLIST = [
    "AAPL", "MSFT", "NVDA", "AMZN", "GOOGL", "META", "TSLA", "BRK.B",
    "JPM", "V", "UNH", "XOM", "JNJ", "WMT", "PG", "MA", "HD", "CVX",
    "MRK", "ABBV", "LLY", "AVGO", "COST", "PEP", "ADBE", "AMD", "CRM",
    "NFLX", "ORCL", "INTC",
]

CATALYST_QUERIES = [
    "{ticker} earnings beat surprise analyst upgrade 2024 2025",
    "{ticker} revenue guidance raise product launch acquisition",
    "{ticker} stock news catalyst today",
]

BULLISH_KEYWORDS = [
    "beat", "surprise", "upgrade", "raised guidance", "approved", "acquisition",
    "partnership", "record", "strong", "exceeds", "positive", "bullish", "rally",
    "outperform", "buy", "overweight",
]
BEARISH_KEYWORDS = [
    "miss", "downgrade", "cut guidance", "recall", "lawsuit", "investigation",
    "weak", "below", "disappoints", "negative", "bearish", "sell", "underperform",
    "underweight", "loss",
]


def score_article(content: str) -> float:
    """Score article sentiment from -10 to +10."""
    content_lower = content.lower()
    bull = sum(1 for kw in BULLISH_KEYWORDS if kw in content_lower)
    bear = sum(1 for kw in BEARISH_KEYWORDS if kw in content_lower)
    raw = bull - bear
    return max(-10.0, min(10.0, float(raw * 1.5)))


def research_ticker(client: TavilyClient, ticker: str) -> dict:
    """Run Tavily searches for a ticker and return aggregated score + sources."""
    all_results = []
    for query_template in CATALYST_QUERIES:
        query = query_template.format(ticker=ticker)
        try:
            response = client.search(
                query=query,
                search_depth="advanced",
                max_results=5,
                include_answer=True,
            )
            all_results.extend(response.get("results", []))
        except Exception as exc:
            log.warning("Tavily error for %s query '%s': %s", ticker, query, exc)

    if not all_results:
        return {"ticker": ticker, "score": 0.0, "sources": [], "summary": "No data"}

    scores = []
    sources = []
    for r in all_results:
        content = r.get("content", "") + " " + r.get("title", "")
        s = score_article(content)
        scores.append(s)
        sources.append({
            "title": r.get("title", ""),
            "url": r.get("url", ""),
            "score": s,
        })

    avg_score = sum(scores) / len(scores) if scores else 0.0
    top_sources = sorted(sources, key=lambda x: abs(x["score"]), reverse=True)[:3]

    return {
        "ticker": ticker,
        "score": round(avg_score, 2),
        "sources": top_sources,
        "summary": f"{len(all_results)} articles analyzed",
    }


def run_premarket_scan() -> list[dict]:
    """Full pre-market scan: research all tickers and return sorted watchlist."""
    if not TAVILY_API_KEY:
        raise RuntimeError("TAVILY_API_KEY not set in environment")

    client = TavilyClient(api_key=TAVILY_API_KEY)
    results = []

    log.info("Starting pre-market scan for %d tickers", len(WATCHLIST))
    for ticker in WATCHLIST:
        result = research_ticker(client, ticker)
        results.append(result)
        log.info("  %-8s  score=%+.1f  (%s)", ticker, result["score"], result["summary"])

    # Sort by absolute score descending — highest conviction first
    results.sort(key=lambda x: abs(x["score"]), reverse=True)
    return results


def save_research_log(results: list[dict]) -> Path:
    """Persist research output as JSON for the trading engine to consume."""
    Path("logs").mkdir(exist_ok=True)
    today = date.today().isoformat()
    output_path = Path(f"logs/research_{today}.json")

    payload = {
        "date": today,
        "generated_at": datetime.utcnow().isoformat() + "Z",
        "tickers_scanned": len(results),
        "top_opportunities": [r for r in results if r["score"] >= 5.0],
        "full_results": results,
    }

    with output_path.open("w") as f:
        json.dump(payload, f, indent=2)

    log.info("Research log saved to %s", output_path)
    return output_path


def get_todays_watchlist(min_score: float = 5.0) -> list[dict]:
    """Load today's research log and return tickers above min_score threshold."""
    today = date.today().isoformat()
    log_path = Path(f"logs/research_{today}.json")

    if not log_path.exists():
        log.warning("No research log found for %s — running scan now", today)
        results = run_premarket_scan()
        save_research_log(results)
        return [r for r in results if r["score"] >= min_score]

    with log_path.open() as f:
        data = json.load(f)

    return [r for r in data["full_results"] if r["score"] >= min_score]


if __name__ == "__main__":
    results = run_premarket_scan()
    path = save_research_log(results)

    print("\n=== TOP OPPORTUNITIES ===")
    for r in results[:10]:
        bar = "+" * max(0, int(r["score"])) if r["score"] > 0 else "-" * max(0, int(abs(r["score"])))
        print(f"  {r['ticker']:<8} {r['score']:+.1f}  {bar}")
    print(f"\nFull log: {path}")
