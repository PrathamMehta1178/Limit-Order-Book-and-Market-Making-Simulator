import csv

from lob.models import Trade
from lob.trade_log import HEADER, log_trades


def read_rows(path):
    with open(path, newline="") as f:
        return list(csv.reader(f))


def test_creates_file_with_header_and_rows(tmp_path):
    path = tmp_path / "trades.csv"
    log_trades([Trade(1, 2, 10050, 5)], path)
    rows = read_rows(path)
    assert rows[0] == HEADER
    assert rows[1][1:] == ["1", "2", "100.50", "5"]


def test_appends_without_repeating_header(tmp_path):
    path = tmp_path / "trades.csv"
    log_trades([Trade(1, 2, 10000, 1)], path)
    log_trades([Trade(3, 4, 10100, 2)], path)
    rows = read_rows(path)
    assert len(rows) == 3          # one header + two trades
    assert rows.count(HEADER) == 1


def test_no_trades_writes_nothing(tmp_path):
    path = tmp_path / "trades.csv"
    log_trades([], path)
    assert not path.exists()