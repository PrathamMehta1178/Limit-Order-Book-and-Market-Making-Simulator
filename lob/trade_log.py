import csv
from pathlib import Path

from lob.models import Trade

HEADER = ["timestamp", "buy_order_id", "sell_order_id", "price", "quantity"]


def log_trades(trades: list[Trade], path: str | Path = "trades.csv") -> None:
    """Append trades to a CSV file, writing the header only when the file is new."""
    if not trades:
        return  # nothing to write

    path = Path(path)
    is_new = not path.exists() or path.stat().st_size == 0

    # "a" = append mode, so earlier trades are kept.
    # newline="" stops the csv module from adding blank lines between rows
    with path.open("a", newline="") as f:
        writer = csv.writer(f)
        if is_new:
            writer.writerow(HEADER)
        for t in trades:
            writer.writerow([
                t.timestamp.isoformat(timespec="seconds"),
                t.buy_order_id,
                t.sell_order_id,
                f"{t.price / 100:.2f}",  # integer cents -> dollars, e.g. 10050 -> "100.50"
                t.quantity,
            ])