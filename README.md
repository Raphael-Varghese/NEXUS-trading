# NEXUS Trading

A professional desktop financial workstation with integrated digital-asset markets, portfolio management, market intelligence, and a dedicated cybersecurity workspace.

## Workspaces

- **NEXUS Terminal** — multi-panel equities workstation with watchlists, live quote updates, market order entry, account metrics, positions, and executions.
- **NEXUS Exchange** — digital-asset pairs, quote stream, indicative order book, trade ticket, balances, and recent executions.
- **NEXUS OS** — dedicated contained cybersecurity workspace with terminal commands for workspace status, markets, portfolio, and contract listings.

## Requirements

- Windows 10/11, macOS, or Linux
- Python 3.11+

## Install on Windows

```powershell
cd NEXUS-trading
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -e .
python -m nexus
```

Or install dependencies directly with `pip install -r requirements.txt` and launch with `python -m nexus`.

## Tests

```powershell
pip install -e .[dev]
pytest
```

## Data and security boundaries

The application currently generates its own fictional market data and stores account state locally in SQLite at `~/.nexus-trading/nexus.db`. It does not connect to brokerages or execute real trades. The NEXUS OS terminal accepts application commands only; it does not invoke the host shell, scan external systems, or access external networks.

## Current status

Version 0.1.0 — initial development build. Core order execution, account persistence, quote updates, and three workspace shells are implemented. Advanced chart rendering, limit orders, short selling, company management, economic calendar, richer contracts, and AI counterparties remain planned.
