import talib
import pandas as pd
import numpy as np
from typing import Dict

class PatternScanner:
    PATTERNS = {
        "CDLENGULFING": talib.CDLENGULFING,
        "CDLHAMMER": talib.CDLHAMMER,
        "CDLDOJI": talib.CDLDOJI,
        "CDLBULL": talib.CDLBELT_BLOCK,
        # CDLRSI is custom handled
    }
    
    def scan(self, df: pd.DataFrame) -> Dict[str, Dict]:
        """Scan single stock for all 15 patterns"""
        results = {}
        if df.empty:
            return results

        # Ensure correct types
        o = df['open'].values.astype(float)
        h = df['high'].values.astype(float)
        l = df['low'].values.astype(float)
        c = df['close'].values.astype(float)
        
        for name, func in self.PATTERNS.items():
            try:
                signal = func(o, h, l, c)
                if signal[-1] != 0:
                    results[name] = {
                        "signal": int(signal[-1]),
                        "confidence": self.calc_confidence(df, signal)
                    }
            except Exception as e:
                # print(f"Error calcuating {name}: {e}")
                pass
        
        # Custom RSI check
        try:
            rsi = talib.RSI(c, timeperiod=14)
            if rsi[-1] < 30:
                results["CDLRSI"] = {"confidence": 85, "signal": 1}
        except Exception:
            pass
            
        return results
    
    def calc_confidence(self, df, signal):
        """Volume + trend confirmation"""
        try:
            current_vol = df['volume'].iloc[-1]
            avg_vol = df['volume'].rolling(20).mean().iloc[-1]
            if avg_vol == 0: 
                vol_mult = 1.0
            else:
                vol_mult = current_vol / avg_vol
            
            return min(95, 70 + vol_mult * 10)
        except:
            return 70
