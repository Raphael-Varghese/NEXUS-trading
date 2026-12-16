from __future__ import annotations

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QAction, QFont
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel,
    QTabWidget, QTableWidget, QTableWidgetItem, QHeaderView, QFrame,
    QComboBox, QDoubleSpinBox, QPushButton, QMessageBox, QPlainTextEdit,
    QSplitter, QStatusBar, QLineEdit
)

from nexus.market import MarketEngine
from nexus.store import Store


def panel(title: str) -> tuple[QFrame, QVBoxLayout]:
    frame = QFrame()
    frame.setObjectName("panel")
    layout = QVBoxLayout(frame)
    layout.setContentsMargins(10, 8, 10, 10)
    heading = QLabel(title.upper())
    heading.setStyleSheet("color:#93a2af;font-size:9pt;font-weight:600;letter-spacing:1px;padding-bottom:4px")
    layout.addWidget(heading)
    return frame, layout


def money(value: float) -> str:
    return f"${value:,.2f}"


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("NEXUS Trading | Professional Workstation")
        self.resize(1500, 920)
        self.market = MarketEngine()
        self.store = Store()
        self._build_menu()
        self.tabs = QTabWidget()
        self.setCentralWidget(self.tabs)
        self._build_terminal()
        self._build_exchange()
        self._build_os()
        self.statusBar().showMessage("CONNECTED  |  LOCAL MARKET FEED  |  ACCOUNT: PRIMARY")
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._tick)
        self.timer.start(2500)
        self.refresh_all()

    def _build_menu(self) -> None:
        file_menu = self.menuBar().addMenu("File")
        refresh = QAction("Refresh workspace", self)
        refresh.triggered.connect(self.refresh_all)
        file_menu.addAction(refresh)
        file_menu.addSeparator()
        quit_action = QAction("Exit", self)
        quit_action.triggered.connect(self.close)
        file_menu.addAction(quit_action)
        self.menuBar().addMenu("Markets")
        self.menuBar().addMenu("Portfolio")
        self.menuBar().addMenu("Analytics")
        self.menuBar().addMenu("Window")
        self.menuBar().addMenu("Help")

    def _metric(self, title: str, value: str, sub: str = "") -> QFrame:
        f = QFrame(); f.setObjectName("panel")
        l = QVBoxLayout(f); l.setContentsMargins(12, 9, 12, 9)
        t = QLabel(title.upper()); t.setObjectName("muted")
        v = QLabel(value); v.setStyleSheet("font-size:19pt;font-weight:600;color:#edf2f6")
        l.addWidget(t); l.addWidget(v)
        if sub:
            s = QLabel(sub); s.setObjectName("muted"); l.addWidget(s)
        return f

    def _build_terminal(self) -> None:
        page = QWidget(); root = QVBoxLayout(page)
        metrics = QHBoxLayout()
        self.cash_metric = self._metric("Available funds", "$100,000.00")
        self.equity_metric = self._metric("Portfolio value", "$100,000.00")
        self.pnl_metric = self._metric("Today's P&L", "$0.00", "Realized + unrealized")
        self.buying_metric = self._metric("Buying power", "$100,000.00")
        for w in (self.cash_metric, self.equity_metric, self.pnl_metric, self.buying_metric): metrics.addWidget(w)
        root.addLayout(metrics)
        split = QSplitter(Qt.Horizontal)
        left = QWidget(); ll = QVBoxLayout(left); ll.setContentsMargins(0,0,4,0)
        watch_frame, wl = panel("Market watch")
        self.watch = self._table(["Symbol", "Description", "Last", "Change %", "Bid", "Ask", "Volume"])
        wl.addWidget(self.watch); ll.addWidget(watch_frame)
        right = QWidget(); rl = QVBoxLayout(right); rl.setContentsMargins(4,0,0,0)
        order_frame, ol = panel("Order entry")
        form = QGridLayout()
        self.order_symbol = QComboBox(); self.order_symbol.addItems([s for s, i in self.market.instruments.items() if i.asset_class == "Equity"])
        self.order_side = QComboBox(); self.order_side.addItems(["BUY", "SELL"])
        self.order_qty = QDoubleSpinBox(); self.order_qty.setRange(0.000001, 100000000); self.order_qty.setDecimals(4); self.order_qty.setValue(10)
        self.order_type = QComboBox(); self.order_type.addItems(["Market"])
        form.addWidget(QLabel("Instrument"),0,0); form.addWidget(self.order_symbol,0,1)
        form.addWidget(QLabel("Side"),1,0); form.addWidget(self.order_side,1,1)
        form.addWidget(QLabel("Quantity"),2,0); form.addWidget(self.order_qty,2,1)
        form.addWidget(QLabel("Order type"),3,0); form.addWidget(self.order_type,3,1)
        ol.addLayout(form)
        buttons = QHBoxLayout(); buy = QPushButton("BUY / ROUTE"); buy.setObjectName("buy"); sell = QPushButton("SELL / ROUTE"); sell.setObjectName("sell")
        buy.clicked.connect(lambda: self._submit_order("BUY")); sell.clicked.connect(lambda: self._submit_order("SELL"))
        buttons.addWidget(buy); buttons.addWidget(sell); ol.addLayout(buttons)
        self.order_preview = QLabel("Select an instrument to view the indicative quote."); self.order_preview.setObjectName("muted"); ol.addWidget(self.order_preview)
        rl.addWidget(order_frame)
        positions_frame, pl = panel("Open positions")
        self.positions = self._table(["Symbol", "Quantity", "Mark", "Market value"]); pl.addWidget(self.positions); rl.addWidget(positions_frame)
        split.addWidget(left); split.addWidget(right); split.setSizes([900, 480]); root.addWidget(split, 1)
        orders_frame, ohl = panel("Recent executions")
        self.orders = self._table(["Time", "Symbol", "Side", "Quantity", "Price", "Status"]); self.orders.setMaximumHeight(175); ohl.addWidget(self.orders); root.addWidget(orders_frame)
        self.tabs.addTab(page, "NEXUS TERMINAL")
        self.order_symbol.currentTextChanged.connect(self._update_preview)

    def _build_exchange(self) -> None:
        page = QWidget(); root = QVBoxLayout(page)
        top = QHBoxLayout()
        self.crypto_pair = QComboBox(); self.crypto_pair.addItems([s for s, i in self.market.instruments.items() if i.asset_class == "Crypto"])
        self.crypto_price = QLabel("—"); self.crypto_price.setStyleSheet("font-size:25pt;font-weight:650")
        self.crypto_change = QLabel("—")
        top.addWidget(QLabel("MARKET")); top.addWidget(self.crypto_pair); top.addSpacing(20); top.addWidget(self.crypto_price); top.addWidget(self.crypto_change); top.addStretch()
        root.addLayout(top)
        split = QSplitter(Qt.Horizontal)
        chart_frame, cl = panel("Price history")
        self.chart = QPlainTextEdit(); self.chart.setReadOnly(True); self.chart.setMinimumHeight(330)
        self.chart.setPlainText("PRICE HISTORY\n\nLive quote stream will populate this workspace.")
        cl.addWidget(self.chart); split.addWidget(chart_frame)
        book_frame, bl = panel("Order book")
        self.book = self._table(["Bid size", "Bid price", "Ask price", "Ask size"]); bl.addWidget(self.book); split.addWidget(book_frame)
        root.addWidget(split, 1)
        bottom = QHBoxLayout()
        ticket, tl = panel("Trade")
        self.crypto_side = QComboBox(); self.crypto_side.addItems(["BUY", "SELL"])
        self.crypto_qty = QDoubleSpinBox(); self.crypto_qty.setDecimals(6); self.crypto_qty.setRange(0.000001, 100000000); self.crypto_qty.setValue(0.01)
        tl.addWidget(QLabel("Side")); tl.addWidget(self.crypto_side); tl.addWidget(QLabel("Quantity")); tl.addWidget(self.crypto_qty)
        cb = QPushButton("PLACE ORDER"); cb.setObjectName("buy"); cb.clicked.connect(self._submit_crypto); tl.addWidget(cb)
        self.crypto_balance = QLabel(""); tl.addWidget(self.crypto_balance)
        bottom.addWidget(ticket, 1)
        trades, trl = panel("Recent trades"); self.crypto_trades = self._table(["Time", "Pair", "Side", "Quantity", "Price"]); trl.addWidget(self.crypto_trades); bottom.addWidget(trades, 2)
        root.addLayout(bottom)
        self.tabs.addTab(page, "NEXUS EXCHANGE")
        self.crypto_pair.currentTextChanged.connect(self.refresh_exchange)

    def _build_os(self) -> None:
        page = QWidget(); layout = QHBoxLayout(page)
        side, sl = panel("Workspace")
        for name in ["Overview", "Terminal", "File systems", "Network map", "Contracts", "Activity log"]:
            b = QPushButton(name); b.clicked.connect(lambda checked=False, n=name: self._os_select(n)); sl.addWidget(b)
        sl.addStretch(); layout.addWidget(side)
        main = QWidget(); ml = QVBoxLayout(main)
        self.os_title = QLabel("NEXUS OS  /  SECURITY WORKSPACE"); self.os_title.setStyleSheet("font-size:16pt;font-weight:600")
        self.os_terminal = QPlainTextEdit(); self.os_terminal.setReadOnly(True)
        self.os_terminal.setPlainText("NEXUS OS [Version 0.1.0]\nContained workspace initialized.\n\nType 'help' to view available workspace commands.\n")
        command_row = QHBoxLayout(); self.os_input = QLineEdit(); self.os_input.setPlaceholderText("Enter workspace command…")
        run = QPushButton("EXECUTE"); run.clicked.connect(self._run_os_command); self.os_input.returnPressed.connect(self._run_os_command)
        command_row.addWidget(self.os_input); command_row.addWidget(run)
        ml.addWidget(self.os_title); ml.addWidget(self.os_terminal, 1); ml.addLayout(command_row); layout.addWidget(main, 1)
        self.tabs.addTab(page, "NEXUS OS")

    def _table(self, headers: list[str]) -> QTableWidget:
        table = QTableWidget(0, len(headers)); table.setHorizontalHeaderLabels(headers)
        table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        table.verticalHeader().setVisible(False); table.setAlternatingRowColors(True); table.setSelectionBehavior(QTableWidget.SelectRows)
        table.setEditTriggers(QTableWidget.NoEditTriggers)
        return table

    def _set_rows(self, table: QTableWidget, rows: list[list[str]]) -> None:
        table.setRowCount(len(rows))
        for r, row in enumerate(rows):
            for c, value in enumerate(row):
                item = QTableWidgetItem(value); item.setTextAlignment(Qt.AlignVCenter | (Qt.AlignLeft if c < 2 else Qt.AlignRight))
                if value.startswith("+"): item.setForeground(Qt.green)
                if value.startswith("-"): item.setForeground(Qt.red)
                table.setItem(r, c, item)

    def _submit_order(self, side: str) -> None:
        symbol = self.order_symbol.currentText(); instrument = self.market.get(symbol)
        if not instrument: return
        try:
            self.store.execute_order(symbol, side, self.order_qty.value(), instrument.ask if side == "BUY" else instrument.bid)
        except ValueError as exc:
            QMessageBox.warning(self, "Order rejected", str(exc)); return
        self.refresh_all()

    def _submit_crypto(self) -> None:
        symbol = self.crypto_pair.currentText(); instrument = self.market.get(symbol)
        if not instrument: return
        side = self.crypto_side.currentText()
        try:
            self.store.execute_order(symbol, side, self.crypto_qty.value(), instrument.ask if side == "BUY" else instrument.bid)
        except ValueError as exc:
            QMessageBox.warning(self, "Order rejected", str(exc)); return
        self.refresh_all(); self.refresh_exchange()

    def _update_preview(self) -> None:
        i = self.market.get(self.order_symbol.currentText())
        if i: self.order_preview.setText(f"Bid {i.bid:,.4f}     Ask {i.ask:,.4f}     Last {i.price:,.4f}")

    def refresh_terminal(self) -> None:
        positions = self.store.positions(); equity = self.store.cash
        rows = []
        for symbol, qty in positions.items():
            inst = self.market.get(symbol)
            if inst:
                value = qty * inst.price; equity += value
                rows.append([symbol, f"{qty:,.6g}", money(inst.price), money(value)])
        self.cash_metric.findChildren(QLabel)[1].setText(money(self.store.cash))
        self.equity_metric.findChildren(QLabel)[1].setText(money(equity))
        self.pnl_metric.findChildren(QLabel)[1].setText(money(equity - 100000))
        self.buying_metric.findChildren(QLabel)[1].setText(money(self.store.cash))
        self._set_rows(self.positions, rows)
        watch_rows = []
        for i in self.market.instruments.values():
            if i.asset_class == "Equity":
                watch_rows.append([i.symbol, i.name, money(i.price), f"{i.change:+.2f}%", money(i.bid), money(i.ask), f"{i.volume:,}"])
        self._set_rows(self.watch, watch_rows)
        order_rows = [[r["timestamp"][11:19], r["symbol"], r["side"], f"{r['quantity']:g}", money(r["price"]), r["status"]] for r in self.store.orders()]
        self._set_rows(self.orders, order_rows)
        self._update_preview()

    def refresh_exchange(self) -> None:
        symbol = self.crypto_pair.currentText(); i = self.market.get(symbol)
        if not i: return
        self.crypto_price.setText(money(i.price)); self.crypto_change.setText(f"{i.change:+.2f}%")
        self.crypto_change.setObjectName("positive" if i.change >= 0 else "negative")
        self.chart.setPlainText(f"{i.name} ({i.symbol})\n\nLAST       {money(i.price)}\nBID        {money(i.bid)}\nASK        {money(i.ask)}\n24H CHANGE {i.change:+.2f}%\nVOLUME     {i.volume:,}\n\nMarket data updates continuously. Historical charting is scheduled for the next build.")
        rows = []
        for n in range(8):
            bid = i.bid * (1 - n * 0.0004); ask = i.ask * (1 + n * 0.0004)
            rows.append([f"{random_size(n):,.4f}", money(bid), money(ask), f"{random_size(n+1):,.4f}"])
        self._set_rows(self.book, rows)
        self.crypto_balance.setText(f"Available funds: {money(self.store.cash)}")
        recent = [[r["timestamp"][11:19], r["symbol"], r["side"], f"{r['quantity']:g}", money(r["price"])] for r in self.store.orders() if r["symbol"].endswith("-USD")][:12]
        self._set_rows(self.crypto_trades, recent)

    def _os_select(self, name: str) -> None:
        self.os_title.setText(f"NEXUS OS  /  {name.upper()}")
        self.os_terminal.appendPlainText(f"\n[workspace] {name} selected")

    def _run_os_command(self) -> None:
        command = self.os_input.text().strip(); self.os_input.clear()
        if not command: return
        self.os_terminal.appendPlainText(f"nexus@workstation:~$ {command}")
        parts = command.split(); verb = parts[0].lower()
        if verb == "help":
            output = "Available commands: help, status, markets, portfolio, contracts, clear, whoami"
        elif verb == "status":
            output = "Workspace: ONLINE\nSession: LOCAL\nExternal network access: DISABLED\nMarket engine: ACTIVE"
        elif verb == "markets":
            output = "\n".join(f"{s:10} {money(i.price)}  {i.change:+.2f}%" for s, i in self.market.instruments.items())
        elif verb == "portfolio":
            output = f"Available funds: {money(self.store.cash)}\n" + "\n".join(f"{s}: {q:g}" for s, q in self.store.positions().items())
        elif verb == "contracts":
            output = "Available contracts: endpoint-audit / configuration-review / incident-triage\nAll contract environments are contained workspaces."
        elif verb == "whoami": output = "nexus\\operator"
        elif verb == "clear": self.os_terminal.clear(); output = ""
        else: output = f"Command not found: {verb}. Type 'help' for available commands."
        if output: self.os_terminal.appendPlainText(output)

    def _tick(self) -> None:
        self.market.tick(); self.refresh_terminal(); self.refresh_exchange()
        self.statusBar().showMessage(f"CONNECTED  |  LAST UPDATE {self.market.last_update.astimezone().strftime('%H:%M:%S')}  |  ACCOUNT: PRIMARY")

    def refresh_all(self) -> None:
        self.refresh_terminal(); self.refresh_exchange()

    def closeEvent(self, event) -> None:
        self.store.close(); event.accept()


def random_size(seed: int) -> float:
    import random
    return random.uniform(0.05, 3.5) * (seed + 1)
