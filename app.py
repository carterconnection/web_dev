import json
import sqlite3
from datetime import datetime
from http.server import HTTPServer, SimpleHTTPRequestHandler
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DB_PATH = ROOT / 'leads.db'


def init_db() -> None:
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            '''
            CREATE TABLE IF NOT EXISTS leads (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                service_area TEXT NOT NULL,
                submitted_at TEXT NOT NULL
            )
            '''
        )


class RequestHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def do_POST(self):
        if self.path != '/api/leads':
            self.send_error(404, 'Not Found')
            return

        content_length = int(self.headers.get('Content-Length', 0))
        raw_body = self.rfile.read(content_length)

        try:
            payload = json.loads(raw_body.decode('utf-8'))
        except (json.JSONDecodeError, UnicodeDecodeError):
            self._send_json(400, {'error': 'Invalid JSON body.'})
            return

        name = str(payload.get('name', '')).strip()
        email = str(payload.get('email', '')).strip()
        service_area = str(payload.get('serviceArea', '')).strip()

        if not name or not email or not service_area:
            self._send_json(400, {'error': 'All fields are required.'})
            return

        with sqlite3.connect(DB_PATH) as conn:
            cursor = conn.execute(
                'INSERT INTO leads (name, email, service_area, submitted_at) VALUES (?, ?, ?, ?)',
                (name, email, service_area, datetime.utcnow().isoformat(timespec='seconds') + 'Z'),
            )

        self._send_json(201, {'message': 'Lead captured successfully.', 'id': cursor.lastrowid})

    def _send_json(self, status: int, payload: dict):
        body = json.dumps(payload).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == '__main__':
    init_db()
    server = HTTPServer(('0.0.0.0', 8000), RequestHandler)
    print('Server running on http://0.0.0.0:8000')
    server.serve_forever()
