import sqlite3
from datetime import datetime
from config import DB_PATH

CREATE_SQL = (
    'CREATE TABLE IF NOT EXISTS open_positions '
    '(id INTEGER PRIMARY KEY AUTOINCREMENT, symbol TEXT, direction TEXT, '
    'entry REAL, target REAL, stop REAL, qty INTEGER, ib_order_id INTEGER, '
    'opened_at TEXT, status TEXT DEFAULT "OPEN");'
    'CREATE TABLE IF NOT EXISTS signal_log '
    '(id INTEGER PRIMARY KEY AUTOINCREMENT, timestamp TEXT, signal TEXT, '
    'entry REAL, target REAL, stop REAL, risk_reward REAL, reason TEXT, '
    'amt_state TEXT, session TEXT);'
    'CREATE TABLE IF NOT EXISTS daily_pnl '
    '(date TEXT PRIMARY KEY, realized REAL DEFAULT 0.0, '
    'trades INTEGER DEFAULT 0, wins INTEGER DEFAULT 0, losses INTEGER DEFAULT 0);'
)

class StateManager:
    def __init__(self):
        self.conn = sqlite3.connect(str(DB_PATH), check_same_thread=False)
        for stmt in CREATE_SQL.split(';'):
            stmt = stmt.strip()
            if stmt:
                self.conn.execute(stmt)
        self.conn.commit()

    def save_position(self, signal, qty, ib_order_id):
        self.conn.execute(
            'INSERT INTO open_positions '
            '(symbol,direction,entry,target,stop,qty,ib_order_id,opened_at) '
            'VALUES (?,?,?,?,?,?,?,?)',
            (signal.get('symbol','?'), signal['signal'], signal['entry'],
             signal['target'], signal['stop'], qty, ib_order_id,
             datetime.now().isoformat()))
        self.conn.commit()

    def close_position(self, ib_order_id, exit_price):
        row = self.conn.execute(
            'SELECT * FROM open_positions WHERE ib_order_id=?',
            (ib_order_id,)).fetchone()
        if not row: return None
        pnl = (exit_price - row[3]) * row[6]
        if row[2] == 'SHORT': pnl = -pnl
        self.conn.execute(
            'UPDATE open_positions SET status="CLOSED" WHERE ib_order_id=?',
            (ib_order_id,))
        self._update_daily_pnl(pnl)
        self.conn.commit()
        return pnl

    def get_open_positions(self):
        return self.conn.execute(
            'SELECT * FROM open_positions WHERE status="OPEN"').fetchall()

    def get_daily_pnl(self, date=None):
        date = date or datetime.now().strftime('%Y-%m-%d')
        return self.conn.execute(
            'SELECT * FROM daily_pnl WHERE date=?', (date,)).fetchone()

    def _update_daily_pnl(self, pnl):
        date = datetime.now().strftime('%Y-%m-%d')
        existing = self.get_daily_pnl(date)
        if existing:
            self.conn.execute(
                'UPDATE daily_pnl SET realized=realized+?, trades=trades+1, '
                'wins=wins+?, losses=losses+? WHERE date=?',
                (pnl, 1 if pnl>0 else 0, 1 if pnl<0 else 0, date))
        else:
            self.conn.execute(
                'INSERT INTO daily_pnl (date,realized,trades,wins,losses) '
                'VALUES (?,?,1,?,?)',
                (date, pnl, 1 if pnl>0 else 0, 1 if pnl<0 else 0))
        self.conn.commit()

    def log_signal(self, signal):
        self.conn.execute(
            'INSERT INTO signal_log '
            '(timestamp,signal,entry,target,stop,risk_reward,reason,amt_state,session) '
            'VALUES (?,?,?,?,?,?,?,?,?)',
            (signal.get('timestamp'), signal.get('signal'), signal.get('entry'),
             signal.get('target'), signal.get('stop'), signal.get('net_rr'),
             signal.get('reason'), signal.get('amt_state'), signal.get('session')))
        self.conn.commit()
