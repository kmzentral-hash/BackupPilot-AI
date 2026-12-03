"""Persistent, credential-free job history."""
import sqlite3
from pathlib import Path

class Activity:
    def __init__(self, path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.query('CREATE TABLE IF NOT EXISTS jobs (id INTEGER PRIMARY KEY, action TEXT, status TEXT, started REAL, finished REAL)')
    def query(self, sql, args=()):
        db = sqlite3.connect(self.path, timeout=5)
        try:
            with db:
                return db.execute(sql,args).fetchall()
        finally:
            db.close()
    def add(self, job):
        self.query('INSERT INTO jobs(action,status,started,finished) VALUES (?,?,?,?)', tuple(job[k] for k in ('action','status','started','finished')))
    def recent(self):
        return [dict(zip(('action','status','started','finished'),r)) for r in self.query('SELECT action,status,started,finished FROM jobs ORDER BY id DESC LIMIT 100')]
