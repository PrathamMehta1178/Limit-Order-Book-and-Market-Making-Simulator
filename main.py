from rich.console import Console
from rich.table import Table

from lob.models import Order
from lob.order_book import OrderBook
from lob.stats import compute_stats
from lob.trade_log import log_trades

console = Console()
# documntation 

HELP = """[bold]Commands[/bold]
  buy <price> <qty>    place a buy order   e.g. buy 100.50 10
  sell <price> <qty>   place a sell order  e.g. sell 101 5
  cancel <id>          cancel a resting order
  view                 show the order book
  stats                show trade statistics for this session
  help                 show this message
  quit                 exit"""


def to_cents(text: str) -> int:
    """Turn a price like '100.5' into 10050. round() avoids float errors like 100.49999."""
    return round(float(text) * 100)


def dollars(cents: int) -> str:
    return f"{cents / 100:.2f}"


def show_book(book: OrderBook) -> None:
    """Print bids and asks side by side, best prices at the top."""
    table = Table(title="Order Book")
    table.add_column("Bid ID", style="green")
    table.add_column("Bid Qty", style="green", justify="right")
    table.add_column("Bid Price", style="bold green", justify="right")
    table.add_column("Ask Price", style="bold red", justify="right")
    table.add_column("Ask Qty", style="red", justify="right")
    table.add_column("Ask ID", style="red")

    rows = max(len(book.bids), len(book.asks))
    if rows == 0:
        console.print("[dim]The book is empty.[/dim]")
        return

    for i in range(rows):
        bid = book.bids[i] if i < len(book.bids) else None
        ask = book.asks[i] if i < len(book.asks) else None
        table.add_row(
            str(bid.id) if bid else "",
            str(bid.quantity) if bid else "",
            dollars(bid.price) if bid else "",
            dollars(ask.price) if ask else "",
            str(ask.quantity) if ask else "",
            str(ask.id) if ask else "",
        )
    console.print(table)


def place_order(book: OrderBook, side: str, args: list[str]) -> list:
    if len(args) != 2:
        raise ValueError(f"usage: {side} <price> <qty>")
    order = Order(side, to_cents(args[0]), int(args[1]))
    original_qty = order.quantity

    trades = book.add(order)
    log_trades(trades)

    console.print(f"Order #{order.id}: {side} {original_qty} @ {dollars(order.price)}")
    for t in trades:
        console.print(
            f"  [yellow]TRADE[/yellow] {t.quantity} @ {dollars(t.price)} "
            f"(buy #{t.buy_order_id} / sell #{t.sell_order_id})"
        )
    if order.quantity > 0:
        console.print(f"  {order.quantity} resting in the book")
    return trades


def cancel_order(book: OrderBook, args: list[str]) -> None:
    if len(args) != 1:
        raise ValueError("usage: cancel <id>")
    order_id = int(args[0])
    if book.cancel(order_id):
        console.print(f"Cancelled order #{order_id}")
    else:
        console.print(f"[red]No resting order #{order_id}[/red]")


def show_stats(book: OrderBook, trades: list) -> None:
    """Print a summary of this session's trades plus the current spread."""
    s = compute_stats(trades)
    if s.count == 0:
        console.print("[dim]No trades yet.[/dim]")
    else:
        console.print(f"Trades:      {s.count}")
        console.print(f"Volume:      {s.volume} shares")
        console.print(f"Last price:  {dollars(s.last_price)}")
        console.print(f"High / Low:  {dollars(s.high)} / {dollars(s.low)}")
        console.print(f"VWAP:        {dollars(s.vwap)}")

    bid, ask = book.best_bid(), book.best_ask()
    if bid and ask:
        console.print(
            f"Spread:      {dollars(ask.price - bid.price)}  "
            f"(bid {dollars(bid.price)} / ask {dollars(ask.price)})"
        )
    else:
        console.print("Spread:      n/a (need both a bid and an ask)")


def main() -> None:
    book = OrderBook()
    session_trades = []  # every trade this session, for stats
    console.print("[bold]Limit Order Book Simulator[/bold]  (type 'help' for commands)")

    while True:
        try:
            line = input("> ").strip()
        except (EOFError, KeyboardInterrupt):  # Ctrl+D / Ctrl+C
            break
        if not line:
            continue

        command, *args = line.lower().split()

        try:
            if command in ("buy", "sell"):
                session_trades.extend(place_order(book, command, args))
            elif command == "cancel":
                cancel_order(book, args)
            elif command == "view":
                show_book(book)
            elif command == "stats":
                show_stats(book, session_trades)
            elif command == "help":
                console.print(HELP)
            elif command in ("quit", "exit"):
                break
            else:
                console.print(f"[red]Unknown command '{command}'.[/red] Type 'help'.")
        except ValueError as e:
            # bad numbers ("buy abc 5") and our own usage errors both land here
            console.print(f"[red]Error:[/red] {e}")

    console.print("Bye!")


if __name__ == "__main__":
    main()