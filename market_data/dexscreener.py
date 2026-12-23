from typing import Any
import httpx
from backend.config import settings

class MarketDataError(RuntimeError):
    pass

async def search_pairs(query: str) -> list[dict[str, Any]]:
    if not query.strip():
        raise ValueError("query must not be empty")
    url = f"{settings.dexscreener_base_url.rstrip('/')}/latest/dex/search"
    try:
        async with httpx.AsyncClient(timeout=12.0) as client:
            response = await client.get(url, params={"q": query})
            response.raise_for_status()
            payload = response.json()
    except (httpx.HTTPError, ValueError) as exc:
        raise MarketDataError(f"DexScreener data unavailable: {exc}") from exc
    pairs = payload.get("pairs")
    if not isinstance(pairs, list):
        raise MarketDataError("Provider response did not contain a valid pairs list")
    return [p for p in pairs if isinstance(p, dict)]

def normalize_pair(pair: dict[str, Any]) -> dict[str, Any]:
    liquidity = (pair.get("liquidity") or {}).get("usd")
    volume = (pair.get("volume") or {}).get("h24")
    price = pair.get("priceUsd")
    def number(value):
        try:
            n = float(value)
            return n if n >= 0 and n == n else None
        except (TypeError, ValueError):
            return None
    return {
        "chain_id": pair.get("chainId"),
        "dex_id": pair.get("dexId"),
        "pair_address": pair.get("pairAddress"),
        "base_token": (pair.get("baseToken") or {}).get("symbol"),
        "base_address": (pair.get("baseToken") or {}).get("address"),
        "price_usd": number(price),
        "liquidity_usd": number(liquidity),
        "volume_24h_usd": number(volume),
        "url": pair.get("url"),
        "data_quality": "complete" if number(price) is not None and number(liquidity) is not None else "incomplete",
    }
