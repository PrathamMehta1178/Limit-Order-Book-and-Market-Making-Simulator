# Limit Order Book and Market Making Simulator

A terminal-based limit order book that matches buy and sell orders using price-time priority and logs every trade to a CSV file. Project 9 for CS 193.

## The Problem

This fall at a club's final interview, we simulated a market with a deck of cards and took turns as market makers. I realized I didn't really understand how an exchange matches buyers and sellers, or how a market maker decides what prices to quote. The aim of this project is to build the core of an exchange myself, a limit order book with a matching engine, so I understand those mechanics from the ground up, and then extend it with automated traders and a market-making bot.

## How It Works

- Traders submit **bids** (buy orders) and **asks** (sell orders), each with a price and quantity.
- The order book keeps two sorted lists: bids from highest price to lowest, asks from lowest to highest. Orders at the same price are sorted oldest first (**price-time priority**).
- When a new order arrives, the matching engine trades it against the best order on the other side for as long as the prices cross (bid ≥ ask). One incoming order can fill against several resting orders and price levels.
- Trades execute at the **resting order's price**, the order that was in the book first.
- Partial fills are supported: whatever isn't filled waits in the book.
- Resting orders can be cancelled by ID.
- Every trade, including partial fills, is appended to `trades.csv`.
- Prices are stored internally as integer cents so floating-point rounding never affects matching.

![System diagram](Flowchart.png)
 
### Project structure

```
├── main.py                 # terminal interface (command loop + Rich display)
├── lob/
│   ├── models.py           # Order and Trade dataclasses
│   ├── order_book.py       # order book, matching engine, cancel
│   ├── stats.py            # trade analytics (volume, VWAP, high/low)
│   └── trade_log.py        # appends trades to trades.csv
├── tests/
│   ├── test_order_book.py  # matching, priority, partial fills, cancel
│   └── test_trade_log.py   # CSV logging
└── requirements.txt
```

## Tech Stack

- **Language:** Python 3.10+ (developed on Python 3.14)
- **Libraries:** `rich` for the terminal tables and colors. Standard library: `dataclasses`, `csv`, `datetime`, `itertools`, `pathlib`
- **Testing:** `pytest`
- **Tools:** Git and GitHub, VS Code
- **Data storage:** local CSV file (`trades.csv`), created automatically on the first trade
- **External data sources:** none

## Setup and Running

**Requirements:** Python 3.10 or newer, and Git.

1. Clone the repo and enter the folder:
   ```bash
   git clone https://github.com/PrathamMehta1178/Limit-Order-Book-and-Market-Making-Simulator.git
   cd Limit-Order-Book-and-Market-Making-Simulator
   ```

2. Create and activate a virtual environment:

   **Windows (PowerShell):**
   ```powershell
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   ```

3. Install the dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Run the simulator:
   ```bash
   python main.py
   ```

5. (Optional) Run the tests:
   ```bash
   pytest -v
   ```

### Commands

| Command | Example | What it does |
|---|---|---|
| `buy <price> <qty>` | `buy 100.50 10` | Place a buy order |
| `sell <price> <qty>` | `sell 101 5` | Place a sell order |
| `cancel <id>` | `cancel 3` | Cancel a resting order |
| `view` | `view` | Show the order book |
| `stats` | `stats` | Show trade statistics and the current spread |
| `help` | `help` | List commands |
| `quit` | `quit` | Exit |

### Example session

Two asks rest in the book, a bid rests below them, then a buy for 8 sweeps through both ask levels:

```
Limit Order Book Simulator  (type 'help' for commands)
> sell 100 5
Order #1: sell 5 @ 100.00
  5 resting in the book
> sell 101 5
Order #2: sell 5 @ 101.00
  5 resting in the book
> buy 99.50 3
Order #3: buy 3 @ 99.50
  3 resting in the book
> view
                          Order Book
┏━━━━━━━━┳━━━━━━━━━┳━━━━━━━━━━━┳━━━━━━━━━━━┳━━━━━━━━━┳━━━━━━━━┓
┃ Bid ID ┃ Bid Qty ┃ Bid Price ┃ Ask Price ┃ Ask Qty ┃ Ask ID ┃
┡━━━━━━━━╇━━━━━━━━━╇━━━━━━━━━━━╇━━━━━━━━━━━╇━━━━━━━━━╇━━━━━━━━┩
│ 3      │       3 │     99.50 │    100.00 │       5 │ 1      │
│        │         │           │    101.00 │       5 │ 2      │
└────────┴─────────┴───────────┴───────────┴─────────┴────────┘
> buy 101 8
Order #4: buy 8 @ 101.00
  TRADE 5 @ 100.00 (buy #4 / sell #1)
  TRADE 3 @ 101.00 (buy #4 / sell #2)
> view
                          Order Book
┏━━━━━━━━┳━━━━━━━━━┳━━━━━━━━━━━┳━━━━━━━━━━━┳━━━━━━━━━┳━━━━━━━━┓
┃ Bid ID ┃ Bid Qty ┃ Bid Price ┃ Ask Price ┃ Ask Qty ┃ Ask ID ┃
┡━━━━━━━━╇━━━━━━━━━╇━━━━━━━━━━━╇━━━━━━━━━━━╇━━━━━━━━━╇━━━━━━━━┩
│ 3      │       3 │     99.50 │    101.00 │       2 │ 2      │
└────────┴─────────┴───────────┴───────────┴─────────┴────────┘
> cancel 3
Cancelled order #3
> quit
Bye!
```

The buy filled 5 at $100.00 (the best ask) and 3 at $101.00. Each trade happened at the resting ask's price. The resulting `trades.csv`:

```
timestamp,buy_order_id,sell_order_id,price,quantity
2026-11-29T00:01:11,4,1,100.00,5
2026-11-29T00:01:11,4,2,101.00,3
```

Bad input such as `buy abc 5` or `sell 100` prints an error message, and the program keeps running.

### Trade statistics

Running `stats` right after the `buy 101 8` in the session above (before the cancel) summarizes the trades and shows the current spread:

```
> stats
Trades:      2
Volume:      8 shares
Last price:  101.00
High / Low:  101.00 / 100.00
VWAP:        100.38
Spread:      1.50  (bid 99.50 / ask 101.00)
```

VWAP (volume-weighted average price) is the total dollars traded divided by total shares traded: (5 × $100 + 3 × $101) / 8 = $100.38.

## Roadmap

### MVP (completed)
- [x] Plan the project: priority matrix and system flowchart
- [x] Set up the repo, virtual environment, and project structure
- [x] `Order` and `Trade` dataclasses with input validation
- [x] Order book storing bids and asks in price-time priority
- [x] Matching engine with partial fills and multi-level sweeps
- [x] Order cancellation by ID
- [x] Trade log saved to `trades.csv`
- [x] Terminal interface with a Rich order book display
- [x] Error handling for invalid commands and input
- [x] Test suite (16 pytest tests)
- [x] Update the system diagram to match the final code (the original logged trades only on a full fill and matched only once per order)

### V2 features (Schedule quadrant)
- [x] Trade analytics: `stats` command showing trade count, volume, last price, high/low, VWAP, and the current spread (built on the `feature/trade-stats` branch)

### Future plans
- [ ] Automated traders that send randomized orders so the market moves on its own
- [ ] Market-making bot that continuously quotes a bid and an ask around the mid price
- [ ] Track the bot's inventory and profit/loss
- [ ] Charts of trade history with matplotlib

## Demo

Video walkthrough: [link](https://youtu.be/SbfbUKbGwww)
