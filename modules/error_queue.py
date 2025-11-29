import json
import sqlite3
import math
from datetime import datetime, timedelta
from threading import Lock

class ErrorQueue:
    def __init__(self, db_path='/tmp/error_queue.db', base_delay=10, max_delay=3600):
        self.db_path = db_path
        self.lock = Lock()
        self.base_delay = base_delay  # 10 seconds base
        self.max_delay = max_delay    # 1 hour max
        self._init_db()
    
    def _init_db(self):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute('''
                CREATE TABLE IF NOT EXISTS failed_jobs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    job_type TEXT NOT NULL,
                    payload TEXT NOT NULL,
                    error_message TEXT,
                    retry_count INTEGER DEFAULT 0,
                    max_retries INTEGER DEFAULT 3,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_retry_at TIMESTAMP,
                    status TEXT DEFAULT 'pending'
                )
            ''')
            conn.commit()
    
    def enqueue(self, job_type, payload, max_retries=3):
        """Add a job to the retry queue"""
        with self.lock:
            with sqlite3.connect(self.db_path) as conn:
                conn.execute('''
                    INSERT INTO failed_jobs (job_type, payload, max_retries, status)
                    VALUES (?, ?, ?, ?)
                ''', (job_type, json.dumps(payload), max_retries, 'pending'))
                conn.commit()
    
    def get_pending_jobs(self, limit=10):
        """Get jobs ready for retry using exponential backoff"""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute('''
                SELECT * FROM failed_jobs 
                WHERE status = 'pending' AND retry_count < max_retries
                AND (last_retry_at IS NULL OR 
                     datetime(last_retry_at) <= datetime('now', '-' || ? || ' seconds'))
                ORDER BY created_at ASC
                LIMIT ?
            ''', (self._calculate_backoff(0), limit))
            return [dict(row) for row in cursor.fetchall()]
    
    def _calculate_backoff(self, retry_count):
        """Calculate exponential backoff with jitter"""
        if retry_count >= 10:
            return self.max_delay
        
        delay = self.base_delay * (2 ** retry_count)
        delay = min(delay, self.max_delay)
        
        # Add jitter (±10%)
        jitter = delay * 0.1
        import random
        delay = delay + random.uniform(-jitter, jitter)
        
        return int(delay)
    
    def mark_retry(self, job_id, error_msg=None):
        """Mark a job as retried"""
        with self.lock:
            with sqlite3.connect(self.db_path) as conn:
                conn.execute('''
                    UPDATE failed_jobs 
                    SET retry_count = retry_count + 1, 
                        last_retry_at = CURRENT_TIMESTAMP,
                        error_message = ?
                    WHERE id = ?
                ''', (error_msg, job_id))
                conn.commit()
    
    def mark_success(self, job_id):
        """Mark a job as successfully processed"""
        with self.lock:
            with sqlite3.connect(self.db_path) as conn:
                conn.execute('''
                    UPDATE failed_jobs SET status = 'success' WHERE id = ?
                ''', (job_id,))
                conn.commit()
    
    def mark_failed(self, job_id):
        """Mark a job as permanently failed"""
        with self.lock:
            with sqlite3.connect(self.db_path) as conn:
                conn.execute('''
                    UPDATE failed_jobs SET status = 'failed' WHERE id = ?
                ''', (job_id,))
                conn.commit()

error_queue = ErrorQueue()
