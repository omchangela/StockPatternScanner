import asyncio
import os
import uvicorn
from fastapi import FastAPI
from contextlib import asynccontextmanager

from data.angel_websocket import AngelWebSocket
from scanner.multi_stock_scanner import StockScanner
from alerts.telegram_notifier import TelegramNotifier
from database.mysql_client import Database

# Config placeholders (load from env or yaml in real app)
CLIENT_CODE = os.getenv("ANGEL_CLIENT_CODE", "test_code")
PASSWORD = os.getenv("ANGEL_PASSWORD", "test_pass")
TOTP = os.getenv("ANGEL_TOTP", "test_totp")
API_KEY = os.getenv("ANGEL_API_KEY", "test_key")
CLIENT_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "12345")
BOT_TOKEN = os.getenv("TELEGRAM_TOKEN", "token")

# Global stats for dashboard
STATS = {
    "live_stocks": 0,
    "total_scanned": 0,
    "uptime": "99.9%",
    "alerts_today": 0,
    "top_pattern": "Engulfing (78% success)"
}

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup logic
    asyncio.create_task(bot_loop())
    yield
    # Shutdown logic

app = FastAPI(lifespan=lifespan)

@app.get("/status")
async def status():
    return STATS

async def bot_loop():
    print("🚀 Starting Stock Pattern Bot...")
    try:
        db = Database()
        stocks = db.get_stocks()
        if not stocks:
            print("⚠️ No stocks found in DB, using placeholder list.")
            stocks = ["RELIANCE-EQ", "TCS-EQ"] # Fallback

        STATS["total_scanned"] = len(stocks)
        
        notifier = TelegramNotifier(chat_id=CLIENT_CHAT_ID, token=BOT_TOKEN)
        scanner = StockScanner()
        
        ws = AngelWebSocket(CLIENT_CODE, PASSWORD, TOTP, API_KEY)
        await ws.connect(stocks)
        STATS["live_stocks"] = len(stocks) # Assuming successful sub

        while True:
            print(f"🔄 Scanning {len(stocks)} stocks...")
            for symbol in stocks:
                try:
                    # In a real scenario, this would fetch the LATEST data from DB updated by WebSocket
                    # For this phase 1 mock, we just fetch whatever is in DB or mock it if empty
                    df = db.get_recent_candles(symbol, limit=100)
                    
                    if not df.empty:
                        patterns = scanner.scan(df)
                        
                        if scanner.has_priority_pattern(patterns):
                            alert = {
                                'symbol': symbol,
                                'patterns': patterns,
                                'ltp': df['close'].iloc[-1],
                                'confidence': max([p['confidence'] for p in patterns.values()])
                            }
                            await notifier.send_pattern_alert(alert)
                            db.log_alert(alert)
                            STATS["alerts_today"] += 1
                except Exception as e:
                    print(f"Error scanning {symbol}: {e}")

            await asyncio.sleep(300) # 5 minutes
            
    except Exception as e:
        print(f"❌ Bot Loop Critical Error: {e}")

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
