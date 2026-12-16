from __future__ import annotations

import sqlite3
from pathlib import Path
from datetime import datetime, timezone


class Store:
    def __init__(self, path: Path | None = None) -> None:
        self.path = path or Path.home() / ".nexus-trading" / "nexus.db"
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(self.path)
        self.db.row_factory = sqlite3.Row
        self._init()

    def _init(self) -> None:
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS account (id INTEGER PRIMARY KEY CHECK(id=1), cash REAL NOT NULL);
        INSERT OR IGNORE INTO account(id,cash) VALUES(1,100000.00);
        CREATE TABLE IF NOT EXISTS positions (symbol TEXT PRIMARY KEY, quantity REAL NOT NULL);
        CREATE TABLE IF NOT EXISTS orders (id INTEGER PRIMARY KEY AUTOINCREMENT, timestamp TEXT NOT NULL, symbol TEXT NOT NULL, side TEXT NOT NULL, quantity REAL NOT NULL, price REAL NOT NULL, status TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS journal (id INTEGER PRIMARY KEY AUTOINCREMENT, timestamp TEXT NOT NULL, message TEXT NOT NULL);
        """)
        self.db.commit()

    @property
    def cash(self) -> float:
        return float(self.db.execute("SELECT cash FROM account WHERE id=1").fetchone()[0])

    def positions(self) -> dict[str, float]:
        return {r["symbol"]: float(r["quantity"]) for r in self.db.execute("SELECT * FROM positions")}

    def orders(self):
        return self.db.execute("SELECT * FROM orders ORDER BY id DESC LIMIT 100").fetchall()

    def execute_order(self, symbol: str, side: str, quantity: float, price: float) -> None:
        if quantity <= 0 or price <= 0:
            raise ValueError("Quantity and price must be positive.")
        side = side.upper()
        if side not in {"BUY", "SELL"}:
            raise ValueError("Unsupported order side.")
        positions = self.positions()
        held = positions.get(symbol, 0.0)
        notional = quantity * price
        if side == "BUY" and notional > self.cash:
            raise ValueError("Insufficient available cash.")
        if side == "SELL" and quantity > held:
            raise ValueError("Insufficient available position quantity.")
        with self.db:
            self.db.execute("UPDATE account SET cash=cash+? WHERE id=1", (-notional if side == "BUY" else notional,))
            new_qty = held + (quantity if side == "BUY" else -quantity)
            self.db.execute("INSERT INTO positions(symbol,quantity) VALUES(?,?) ON CONFLICT(symbol) DO UPDATE SET quantity=excluded.quantity", (symbol, new_qty))
            self.db.execute("INSERT INTO orders(timestamp,symbol,side,quantity,price,status) VALUES(?,?,?,?,?,?)", (datetime.now(timezone.utc).isoformat(), symbol, side, quantity, price, "FILLED"))
            self.db.execute("INSERT INTO journal(timestamp,message) VALUES(?,?)", (datetime.now(timezone.utc).isoformat(), f"{side} {quantity:g} {symbol} @ {price:,.4f}"))

    def close(self) -> None:
        self.db.close()
