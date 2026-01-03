import mysql.connector
from mysql.connector import pooling
import os
import time

class Database:
    def __init__(self):
        self._connection_pool = None
        self.init_pool()

    def init_pool(self):
        # Retry logic for DB connection (wait for Docker)
        for _ in range(30):
            try:
                self._connection_pool = mysql.connector.pooling.MySQLConnectionPool(
                    pool_name="stock_bot_pool",
                    pool_size=5,
                    pool_reset_session=True,
                    host=os.getenv("DB_HOST", "db"),
                    user=os.getenv("DB_USER", "root"),
                    password=os.getenv("DB_PASSWORD", "rootpassword"),
                    database=os.getenv("DB_NAME", "stock_bot")
                )
                print("✅ Database connected!")
                break
            except Exception as e:
                if os.getenv("MOCK_DATA", "false").lower() == "true":
                    print("⚠️ Mock Data Mode: Skipping DB connection.")
                    return
                print(f"Waiting for Database... {e}")
                time.sleep(2)

    def get_connection(self):
        return self._connection_pool.get_connection()

    def get_stocks(self):
        if os.getenv("MOCK_DATA", "false").lower() == "true":
            return ["RELIANCE-EQ", "TCS-EQ", "INFY-EQ"]
            
        conn = self.get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT symbol, priority FROM stocks")
        result = cursor.fetchall()
        cursor.close()
        conn.close()
        # Return list of symbols
        return [r['symbol'] for r in result]

    def get_recent_candles(self, symbol, limit=100):
        # We need to return a pandas DataFrame for the scanner
        import pandas as pd
        import numpy as np

        if os.getenv("MOCK_DATA", "false").lower() == "true":
            # Generate Bullish Engulfing pattern mock data
            dates = pd.date_range(end=pd.Timestamp.now(), periods=limit, freq='5min')
            data = {
                'timestamp': dates,
                'open': np.random.uniform(100, 200, limit),
                'high': np.random.uniform(200, 210, limit),
                'low': np.random.uniform(90, 100, limit),
                'close': np.random.uniform(100, 200, limit),
                'volume': np.random.randint(1000, 10000, limit)
            }
            # Inject a specific pattern at the end for testing
            # Bullish Engulfing: Previous Red, Current Green engulfing previous
            data['open'][-2] = 150
            data['close'][-2] = 140 # Red
            data['open'][-1] = 138
            data['close'][-1] = 155 # Green covers Red
            
            return pd.DataFrame(data)

        conn = self.get_connection()
        query = f"""
            SELECT open, high, low, close, volume, timestamp 
            FROM candles 
            WHERE symbol = %s 
            ORDER BY timestamp DESC 
            LIMIT {limit}
        """
        df = pd.read_sql(query, conn, params=(symbol,))
        conn.close()
        return df.iloc[::-1] # Reverse to be chronological

    def log_alert(self, alert):
        if os.getenv("MOCK_DATA", "false").lower() == "true":
            print(f"📝 [MOCK DB] Alert Logged: {alert['symbol']} - {list(alert['patterns'].keys())}")
            return

        conn = self.get_connection()
        cursor = conn.cursor()
        query = """
            INSERT INTO alerts (symbol, pattern, confidence, price, volume_mult, timestamp, alerted)
            VALUES (%s, %s, %s, %s, %s, NOW(), TRUE)
        """
        # alert['patterns'] is a dict, we might want to log each pattern or just the top one
        # simplified for now: log one entry per pattern caught
        for pname, pdata in alert['patterns'].items():
             cursor.execute(query, (
                 alert['symbol'], 
                 pname, 
                 pdata['confidence'], 
                 alert['ltp'], 
                 0.0, # volume_mult placeholder
             ))
        conn.commit()
        cursor.close()
        conn.close()
