@echo off
call venv\Scripts\activate.bat
streamlit run backtest/dashboard.py --server.port 8502
