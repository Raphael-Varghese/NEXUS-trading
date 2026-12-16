from pathlib import Path
import pytest
from nexus.store import Store


def test_buy_and_sell_round_trip(tmp_path: Path):
    store = Store(tmp_path / "test.db")
    store.execute_order("ABC", "BUY", 2, 10)
    assert store.cash == pytest.approx(99980)
    assert store.positions()["ABC"] == pytest.approx(2)
    store.execute_order("ABC", "SELL", 1, 12)
    assert store.cash == pytest.approx(99992)
    assert store.positions()["ABC"] == pytest.approx(1)
    store.close()


def test_reject_overspend(tmp_path: Path):
    store = Store(tmp_path / "test.db")
    with pytest.raises(ValueError):
        store.execute_order("ABC", "BUY", 100000, 2)
    store.close()
