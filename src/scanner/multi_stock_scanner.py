from typing import Dict, List
from .pattern_detector import PatternScanner

class StockScanner:
    def __init__(self):
        self.detector = PatternScanner()
        # Client priority patterns
        self.priority_patterns = ["CDLENGULFING", "CDLHAMMER", "CDLBULL"]

    def scan(self, df) -> Dict[str, Dict]:
        return self.detector.scan(df)
    
    def has_priority_pattern(self, patterns: Dict[str, Dict]) -> bool:
        for p in self.priority_patterns:
            if p in patterns:
                return True
        return False
