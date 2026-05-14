import sqlite3
import os
import json
from datetime import datetime
from typing import List, Dict, Any
from src.models.analysis_result import AnalysisResult

class DBManager:
    """Manages SQLite database for storing analysis history."""
    
    def __init__(self, db_path: str = "history.db"):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS analysis_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    file_path TEXT,
                    timestamp TEXT,
                    quality_score REAL,
                    loc INTEGER,
                    complexity INTEGER,
                    issues_json TEXT,
                    metrics_json TEXT
                )
            """)

    def save_analysis(self, result: AnalysisResult):
        issues_data = [
            {"line": i.line, "type": i.type, "message": i.message} 
            for i in result.issues
        ]
        
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                INSERT INTO analysis_history 
                (file_path, timestamp, quality_score, loc, complexity, issues_json, metrics_json)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                result.file_path,
                datetime.now().isoformat(),
                result.quality_score,
                result.lines_of_code,
                result.cyclomatic_complexity,
                json.dumps(issues_data),
                json.dumps(result.metrics)
            ))

    def get_history(self, limit: int = 50) -> List[Dict[str, Any]]:
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute(
                "SELECT * FROM analysis_history ORDER BY timestamp DESC LIMIT ?", 
                (limit,)
            )
            return [dict(row) for row in cursor.fetchall()]
