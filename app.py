import sqlite3
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)
DB_FILE = 'chat.db'

def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            last_seen DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    c.execute('''
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            content TEXT NOT NULL,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/register_user', methods=['POST'])
def register_user():
    data = request.get_json()
    username = data.get('username', '').strip()
    if username:
        conn = sqlite3.connect(DB_FILE)
        c = conn.cursor()
        c.execute('''
            INSERT INTO users (username, last_seen) VALUES (?, CURRENT_TIMESTAMP)
            ON CONFLICT(username) DO UPDATE SET last_seen = CURRENT_TIMESTAMP
        ''', (username,))
        conn.commit()
        conn.close()
    return jsonify({'status': 'saved', 'username': username})

@app.route('/messages', methods=['GET', 'POST'])
def messages():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    if request.method == 'POST':
        data = request.get_json()
        username = data.get('username', 'Anonymous').strip() or 'Anonymous'
        content = data.get('message', '').strip()
        if content:
            c.execute('''
                INSERT INTO users (username, last_seen) VALUES (?, datetime('now', 'localtime'))
                ON CONFLICT(username) DO UPDATE SET last_seen = datetime('now', 'localtime')
            ''', (username,))
            c.execute(
                "INSERT INTO messages (username, content, timestamp) VALUES (?, ?, datetime('now', 'localtime'))",
                (username, content)
            )
            conn.commit()
        conn.close()
        return jsonify({'status': 'ok'})

    c.execute('SELECT username, content, timestamp FROM messages ORDER BY id ASC LIMIT 50')
    rows = [{'username': r[0], 'message': r[1], 'timestamp': r[2]} for r in c.fetchall()]
    conn.close()
    return jsonify(rows)


if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=10000)
