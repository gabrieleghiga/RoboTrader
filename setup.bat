@echo off
echo === FabioAMT Agent - Windows Setup ===
echo [1/4] Creating virtual environment...
python -m venv venv
echo [2/4] Installing packages...
call venv\Scripts\activate.bat
pip install --upgrade pip -q
pip install -r requirements.txt -q
echo [3/4] Creating .env...
if not exist .env copy .env.example .env
echo [4/4] Creating folders...
if not exist data mkdir data
if not exist logs mkdir logs
echo.
echo Setup complete.
echo Edit .env then run run_backtest.bat or run_agent.bat
pause
