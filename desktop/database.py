import os
import re
import sqlite3
import sys
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path

from werkzeug.security import check_password_hash, generate_password_hash


EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def default_database_path():
    override = os.environ.get("NETSENTINEL_DB")
    if override:
        return Path(override)
    if getattr(sys, "frozen", False):
        executable_dir = Path(sys.executable).resolve().parent
        for app_dir in (executable_dir, executable_dir.parent):
            database_dir = app_dir / "database"
            if database_dir.is_dir():
                return database_dir / "netsentinel.db"
        data_root = Path(os.environ.get("LOCALAPPDATA", Path.home()))
        return data_root / "NetSentinel" / "netsentinel.db"
    return Path(__file__).resolve().parents[1] / "database" / "netsentinel.db"


class ScanStore:
    def __init__(self, path=None):
        self.path = Path(path) if path else default_database_path()
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.initialize()

    @contextmanager
    def connection(self):
        db = sqlite3.connect(self.path)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys = ON")
        try:
            yield db
            db.commit()
        except Exception:
            db.rollback()
            raise
        finally:
            db.close()

    def initialize(self):
        with self.connection() as db:
            db.executescript("""
                CREATE TABLE IF NOT EXISTS users (
                    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    email TEXT UNIQUE NOT NULL,
                    password_hash TEXT NOT NULL,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                );

                CREATE TABLE IF NOT EXISTS scan_history (
                    scan_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    target_ip TEXT NOT NULL,
                    scan_date DATETIME DEFAULT CURRENT_TIMESTAMP,
                    total_ports INTEGER NOT NULL,
                    open_ports INTEGER NOT NULL,
                    closed_ports INTEGER NOT NULL,
                    FOREIGN KEY (user_id) REFERENCES users (user_id) ON DELETE CASCADE
                );

                CREATE TABLE IF NOT EXISTS port_results (
                    result_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    scan_id INTEGER NOT NULL,
                    port_number INTEGER NOT NULL,
                    protocol TEXT NOT NULL,
                    service_name TEXT NOT NULL,
                    status TEXT NOT NULL,
                    FOREIGN KEY (scan_id) REFERENCES scan_history (scan_id) ON DELETE CASCADE
                );

                CREATE INDEX IF NOT EXISTS idx_scan_history_user
                    ON scan_history(user_id);
                CREATE INDEX IF NOT EXISTS idx_port_results_scan
                    ON port_results(scan_id);
            """)
            db.execute(
                "INSERT OR IGNORE INTO users (username, email, password_hash) VALUES (?, ?, ?)",
                ("demo", "demo@example.com", generate_password_hash("demopassword")),
            )

    def authenticate(self, email, password):
        normalized_email = (email or "").strip().lower()
        if not normalized_email or not password:
            return None
        with self.connection() as db:
            user = db.execute(
                "SELECT user_id, username, email, password_hash FROM users WHERE email = ?",
                (normalized_email,),
            ).fetchone()
        if user and check_password_hash(user["password_hash"], password):
            return dict(user)
        return None

    def demo_user(self):
        with self.connection() as db:
            user = db.execute(
                "SELECT user_id, username, email FROM users WHERE email = ?",
                ("demo@example.com",),
            ).fetchone()
        return dict(user) if user else None

    def register(self, username, email, password):
        username = (username or "").strip()
        email = (email or "").strip().lower()
        password = password or ""
        if not username or len(username) > 50:
            raise ValueError("Username must contain 1–50 characters.")
        if not EMAIL_PATTERN.match(email) or len(email) > 120:
            raise ValueError("Enter a valid email address.")
        if len(password) < 8 or not password.strip():
            raise ValueError("Password must be at least 8 characters.")

        try:
            with self.connection() as db:
                cursor = db.execute(
                    "INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)",
                    (username, email, generate_password_hash(password)),
                )
                user_id = cursor.lastrowid
        except sqlite3.IntegrityError as error:
            with self.connection() as db:
                if db.execute("SELECT 1 FROM users WHERE email = ?", (email,)).fetchone():
                    raise ValueError("An account with this email is already registered.") from error
                if db.execute("SELECT 1 FROM users WHERE username = ?", (username,)).fetchone():
                    raise ValueError("This username is already taken.") from error
            raise ValueError("Username or email is already registered.") from error
        return {"user_id": user_id, "username": username, "email": email}

    def save_scan(self, user_id, target, results):
        open_count = sum(result["status"] == "Open" for result in results)
        closed_count = sum(result["status"] == "Closed" for result in results)
        with self.connection() as db:
            cursor = db.execute("""
                INSERT INTO scan_history
                (user_id, target_ip, total_ports, open_ports, closed_ports)
                VALUES (?, ?, ?, ?, ?)
            """, (user_id, target, len(results), open_count, closed_count))
            scan_id = cursor.lastrowid
            db.executemany("""
                INSERT INTO port_results
                (scan_id, port_number, protocol, service_name, status)
                VALUES (?, ?, ?, ?, ?)
            """, [
                (
                    scan_id,
                    result["port_number"],
                    result["protocol"],
                    result["service_name"],
                    result["status"],
                )
                for result in results
            ])
        return scan_id

    def dashboard_data(self, user_id):
        with self.connection() as db:
            totals = db.execute("""
                SELECT
                    COUNT(*) AS scans,
                    COUNT(DISTINCT target_ip) AS targets,
                    COALESCE(SUM(total_ports), 0) AS total_ports,
                    COALESCE(SUM(open_ports), 0) AS open_ports,
                    COALESCE(SUM(closed_ports), 0) AS closed_ports,
                    COALESCE(SUM(total_ports - open_ports - closed_ports), 0) AS unknown_ports
                FROM scan_history WHERE user_id = ?
            """, (user_id,)).fetchone()

            recent = db.execute("""
                SELECT * FROM scan_history WHERE user_id = ?
                ORDER BY scan_date DESC, scan_id DESC LIMIT 6
            """, (user_id,)).fetchall()

            status_rows = db.execute("""
                SELECT pr.status, COUNT(*) AS count
                FROM port_results pr
                JOIN scan_history sh ON sh.scan_id = pr.scan_id
                WHERE sh.user_id = ?
                GROUP BY pr.status
            """, (user_id,)).fetchall()

            activity_rows = db.execute("""
                SELECT date(scan_date) AS scan_day, COUNT(*) AS count
                FROM scan_history
                WHERE user_id = ? AND date(scan_date) >= date('now', '-6 days')
                GROUP BY date(scan_date)
            """, (user_id,)).fetchall()

            services = db.execute("""
                SELECT pr.service_name, COUNT(*) AS count
                FROM port_results pr
                JOIN scan_history sh ON sh.scan_id = pr.scan_id
                WHERE sh.user_id = ? AND pr.status = 'Open'
                GROUP BY pr.service_name
                ORDER BY count DESC, pr.service_name ASC
                LIMIT 5
            """, (user_id,)).fetchall()

        status_counts = {row["status"]: row["count"] for row in status_rows}
        activity_counts = {row["scan_day"]: row["count"] for row in activity_rows}
        today = datetime.now(timezone.utc).date()
        days = [today - timedelta(days=offset) for offset in range(6, -1, -1)]
        return {
            "totals": dict(totals),
            "recent": [dict(row) for row in recent],
            "statuses": {
                name: status_counts.get(name, 0)
                for name in ("Open", "Closed", "Unknown")
            },
            "activity_labels": [day.strftime("%a") for day in days],
            "activity_values": [activity_counts.get(day.isoformat(), 0) for day in days],
            "services": [dict(row) for row in services],
        }

    def history(self, user_id):
        with self.connection() as db:
            scans = db.execute("""
                SELECT * FROM scan_history WHERE user_id = ?
                ORDER BY scan_date DESC, scan_id DESC
            """, (user_id,)).fetchall()
        return [dict(row) for row in scans]

    def scan_details(self, user_id, scan_id):
        with self.connection() as db:
            scan = db.execute("""
                SELECT * FROM scan_history WHERE scan_id = ? AND user_id = ?
            """, (scan_id, user_id)).fetchone()
            if not scan:
                return None
            results = db.execute("""
                SELECT * FROM port_results WHERE scan_id = ? ORDER BY port_number
            """, (scan_id,)).fetchall()
        return dict(scan), [dict(row) for row in results]
