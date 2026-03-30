# FabioAMT Agent

AMT + Volume Profile + CVD trading agent for US equities via IB.

## Quick start (Windows)

1. Run setup:      setup.bat
2. Edit config:    notepad .env
3. Start IB Gateway on port 7497 (paper)
4. Run backtest:   run_backtest.bat  -> http://localhost:8502
5. Run agent:      run_agent.bat     -> http://localhost:8501

## Go-live benchmarks
- Win rate >= 45%
- Expectancy >= $50/trade net of costs
- Profit factor >= 1.4
- Max drawdown <= 15%


## Project structure
fabio_amt_agent/
├── config.py                  # All parameters (loads from .env)
├── core/engine.py             # Master orchestrator
├── dashboard/main.py          # Streamlit live dashboard
├── backtest/                  # 1yr backtest suite
│   ├── runner.py
│   ├── data_loader.py
│   ├── signal_simulator.py
│   ├── trade_simulator.py
│   ├── cvd_approximator.py
│   └── dashboard.py
├── tick_volume_profile.py     # Tick-accurate VP
├── amt_state_machine.py       # Balanced/Breakout/Extended
├── entry_trigger.py           # Volume surge + impulse candle
├── lvn_scorer.py              # Weighted LVN targets
├── cvd_engine.py              # Lee-Ready CVD + 3 roles
├── ib_connection_manager.py   # Auto-reconnect + heartbeat
├── state_manager.py           # SQLite persistence
├── circuit_breaker.py         # 3-level risk protection
├── data_watchdog.py           # Stale data detection
├── pdt_tracker.py             # PDT + swing fallback
├── cost_model.py              # Per-share cost model
├── position_sizer.py          # Dollar-based sizing
├── stock_scanner.py           # ATR x RVOL scanner
├── order_manager.py           # Paper + live execution
├── .env.example               # Config template
├── setup.sh                   # One-command server setup
├── fabio_amt.service          # Systemd unit
├── Makefile                   # Convenience commands
└── requirements.txt           # Python dependencies