from dataclasses import dataclass

from lob.models import Trade


@dataclass(frozen=True)
class TradeStats:
    count: int                # number of trades
    volume: int               # total shares traded
    last_price: int | None    # cents; None if there are no trades yet
    high: int | None          # cents
    low: int | None           # cents
    vwap: float | None        # cents; volume-weighted average price


def compute_stats(trades: list[Trade]) -> TradeStats:
    """Summarize a list of trades. Prices stay in cents, like the rest of the engine."""
    if not trades:
        return TradeStats(count=0, volume=0, last_price=None, high=None, low=None, vwap=None)

    volume = sum(t.quantity for t in trades)
    notional = sum(t.price * t.quantity for t in trades)  # total cents that changed hands
    prices = [t.price for t in trades]

    return TradeStats(
        count=len(trades),
        volume=volume,
        last_price=trades[-1].price,
        high=max(prices),
        low=min(prices),
        vwap=notional / volume,
    )
