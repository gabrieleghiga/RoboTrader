import os
from dotenv import load_dotenv
load_dotenv()

IB_HOST       = os.getenv('IB_HOST',       '127.0.0.1')
IB_PORT       = int(os.getenv('IB_PORT',   '7497'))
IB_CLIENT_ID  = int(os.getenv('IB_CLIENT_ID', '1'))

ACCOUNT_EQUITY     = float(os.getenv('ACCOUNT_EQUITY',     '20000.0'))
PDT_LIMIT          = 3
PDT_SWING_FALLBACK = os.getenv('PDT_SWING_FALLBACK', 'true').lower() == 'true'
TRADING_MODE       = os.getenv('TRADING_MODE', 'PAPER')

RISK_PCT_PER_TRADE  = float(os.getenv('RISK_PCT_PER_TRADE',  '0.01'))
MAX_DAILY_LOSS_PCT  = float(os.getenv('MAX_DAILY_LOSS_PCT',  '0.03'))
MAX_DRAWDOWN_PCT    = float(os.getenv('MAX_DRAWDOWN_PCT',    '0.05'))
MAX_CONSECUTIVE_L   = int(os.getenv('MAX_CONSECUTIVE_LOSSES', '3'))
COOLDOWN_MINUTES    = int(os.getenv('COOLDOWN_MINUTES',       '60'))

MIN_PRICE       = float(os.getenv('MIN_PRICE',       '10.0'))
MIN_ATR_DOLLAR  = float(os.getenv('MIN_ATR_DOLLAR',  '0.40'))
ATR_PERIOD      = 14
MIN_RVOL        = float(os.getenv('MIN_RVOL',        '1.5'))

VP_VALUE_AREA_PCT = 0.70
VP_LVN_THRESHOLD  = 0.02
VP_TICK_SIZE      = 0.01

TF_CONTEXT       = '15 mins'
TF_EXEC          = '1 min'
MIN_TARGET_TICKS = 10
MIN_STOP_TICKS   = 5

SESSION_OPEN_START  = (9,  30)
SESSION_OPEN_END    = (10, 30)
SESSION_POWER_START = (15, 0)
SESSION_POWER_END   = (16, 0)

import pathlib
BASE_DIR = pathlib.Path(__file__).parent
DATA_DIR = BASE_DIR / 'data'
LOG_DIR  = BASE_DIR / 'logs'
DB_PATH  = DATA_DIR / 'fabio_amt_state.db'
DATA_DIR.mkdir(exist_ok=True)
LOG_DIR.mkdir(exist_ok=True)
