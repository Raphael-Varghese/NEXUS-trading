from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
import random


@dataclass
class Instrument:
    symbol: str
    name: str
    price: float
    change: float
    asset_class: str = "Equity"
    bid: float = 0.0
    ask: float = 0.0
    volume: int = 0

    def refresh_quote(self) -> None:
        previous = self.price
        drift = random.gauss(0.00015, 0.008 if self.asset_class == "Crypto" else 0.003)
        self.price = max(0.0001, previous * (1 + drift))
        self.change = (self.price / max(previous, 0.0001) - 1) * 100
        spread = max(self.price * (0.0005 if self.asset_class == "Crypto" else 0.0002), 0.0001)
        self.bid, self.ask = self.price - spread / 2, self.price + spread / 2
        self.volume += random.randint(10, 8000)


class MarketEngine:
    def __init__(self) -> None:
        seeds = [
            ("NVDA", "NVIDIA Corporation", 182.44, "Equity"),
            ("MSFT", "Microsoft Corporation", 521.18, "Equity"),
            ("AAPL", "Apple Inc.", 287.63, "Equity"),
            ("AMZN", "Amazon.com Inc.", 246.71, "Equity"),
            ("GOOGL", "Alphabet Inc.", 193.52, "Equity"),
            ("META", "Meta Platforms", 741.20, "Equity"),
            ("TSLA", "Tesla Inc.", 412.85, "Equity"),
            ("ORCL", "Oracle Corporation", 221.37, "Equity"),
            ("BTC-USD", "Bitcoin", 98420.00, "Crypto"),
            ("ETH-USD", "Ethereum", 3420.50, "Crypto"),
            ("SOL-USD", "Solana", 184.22, "Crypto"),
            ("XRP-USD", "XRP", 2.31, "Crypto"),
            ("ADA-USD", "Cardano", 0.84, "Crypto"),
            ("AVAX-USD", "Avalanche", 36.90, "Crypto"),
        ]
        self.instruments = {s: Instrument(s, n, p, 0.0, c) for s, n, p, c in seeds}
        for instrument in self.instruments.values():
            instrument.bid = instrument.price * 0.9998
            instrument.ask = instrument.price * 1.0002
            instrument.volume = random.randint(50000, 900000)
        self.last_update = datetime.now(timezone.utc)

    def tick(self) -> None:
        for instrument in self.instruments.values():
            instrument.refresh_quote()
        self.last_update = datetime.now(timezone.utc)

    def get(self, symbol: str) -> Instrument | None:
        return self.instruments.get(symbol.upper())
