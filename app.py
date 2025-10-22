from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
import os

app = Flask(__name__, 
           template_folder='templates',
           static_folder='static',
           static_url_path='/static')
app.secret_key = 'your_secret_key_123'  # Use a secure, random key in production
app.config['TEMPLATES_AUTO_RELOAD'] = True

DATABASE = 'online-voting.db'

# Database configuration (supports SQLite by default; set DB_TYPE=mysql for XAMPP/MySQL)
DB_TYPE = os.getenv('DB_TYPE', 'sqlite').lower()
MYSQL_CONFIG = {
    'host': os.getenv('MYSQL_HOST', '127.0.0.1'),
    'port': int(os.getenv('MYSQL_PORT', '3306')),
    'user': os.getenv('MYSQL_USER', 'root'),
    'password': os.getenv('MYSQL_PASSWORD', ''),
    'database': os.getenv('MYSQL_DATABASE', 'online_voting'),
}

def is_mysql():
    return DB_TYPE == 'mysql'

def q(sql: str) -> str:
    # Convert SQLite-style placeholders to MySQL-style when needed
    return sql.replace('?', '%s') if is_mysql() else sql

def get_cursor(conn, dictionary=False):
    if is_mysql():
        return conn.cursor(dictionary=dictionary)
    else:
        return conn.cursor()

def get_db():
    if is_mysql():
        # Lazy import so app still runs without MySQL driver when using SQLite
        import mysql.connector
        conn = mysql.connector.connect(
            host=MYSQL_CONFIG['host'],
            port=MYSQL_CONFIG['port'],
            user=MYSQL_CONFIG['user'],
            password=MYSQL_CONFIG['password'],
            database=MYSQL_CONFIG['database'],
        )
        return conn
    else:
        conn = sqlite3.connect(DATABASE)
        conn.row_factory = sqlite3.Row
        return conn

# Initialize the database
def init_db():
    conn = get_db()
    cursor = get_cursor(conn)

    # Users table
    if is_mysql():
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INT AUTO_INCREMENT PRIMARY KEY,
                email VARCHAR(255) UNIQUE NOT NULL,
                password VARCHAR(255) NOT NULL,
                is_admin TINYINT DEFAULT 0,
                has_voted TINYINT DEFAULT 0
            ) ENGINE=InnoDB
        ''')
    else:
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                is_admin INTEGER DEFAULT 0,
                has_voted INTEGER DEFAULT 0
            )
        ''')

    # Candidates table
    if is_mysql():
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS candidates (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(255) NOT NULL UNIQUE,
                votes INT DEFAULT 0
            ) ENGINE=InnoDB
        ''')
    else:
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS candidates (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                votes INTEGER DEFAULT 0
            )
        ''')

    # Vote history table
    if is_mysql():
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS vote_history (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT NOT NULL,
                candidate_id INT NOT NULL,
                ip_address VARCHAR(45),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                CONSTRAINT fk_vh_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
                CONSTRAINT fk_vh_candidate FOREIGN KEY (candidate_id) REFERENCES candidates(id) ON DELETE CASCADE
            ) ENGINE=InnoDB
        ''')
    else:
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS vote_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                candidate_id INTEGER NOT NULL,
                ip_address TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
                FOREIGN KEY (candidate_id) REFERENCES candidates(id) ON DELETE CASCADE
            )
        ''')

    # Registration history table
    if is_mysql():
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS registration_history (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT NOT NULL,
                email VARCHAR(255) NOT NULL,
                ip_address VARCHAR(45),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                CONSTRAINT fk_rh_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            ) ENGINE=InnoDB
        ''')
    else:
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS registration_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                email TEXT NOT NULL,
                ip_address TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
        ''')

    try:
        cursor.execute('SELECT COUNT(*) FROM candidates')
        count = cursor.fetchone()[0]
        if count == 0:
            cursor.executemany(q('INSERT INTO candidates (name) VALUES (?)'), [
                ('Alice',), ('Bob',), ('Charlie',)
            ])
    except Exception:
        pass

    conn.commit()
    conn.close()

# Initialize database before first request
with app.app_context():
    init_db()

# Home page
@app.route('/')
def index():
    return render_template('index.html')

# Registration
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        email = request.form['email'].strip().lower()
        password = generate_password_hash(request.form['password'])

        conn = get_db()
        try:
            cur = get_cursor(conn)
            cur.execute(q('INSERT INTO users (email, password) VALUES (?, ?)'), (email, password))
            user_id = cur.lastrowid
            # Log registration history
            cur.execute(q('INSERT INTO registration_history (user_id, email, ip_address) VALUES (?, ?, ?)'),
                        (user_id, email, request.remote_addr))
            conn.commit()
            flash("Registration successful. You can now log in.")
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            flash("Email already registered.")
        except Exception:
            flash("Registration failed.")
        finally:
            conn.close()

    return render_template('register.html')

# Login
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        conn = get_db()
        cur = get_cursor(conn, dictionary=True)
        cur.execute(q('SELECT * FROM users WHERE email = ?'), (email,))
        user = cur.fetchone()
        conn.close()

        if user and check_password_hash(user['password'], password):
            session['user_id'] = user['id']
            session['email'] = user['email']
            session['is_admin'] = user['is_admin']
            return redirect(url_for('admin' if user['is_admin'] else 'vote'))
        else:
            flash("Invalid login credentials.")
    return render_template('login.html')

# Logout
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

# Voting page
@app.route('/vote', methods=['GET', 'POST'])
def vote():
    if not session.get('user_id'):
        return redirect(url_for('login'))

    conn = get_db()
    cur = get_cursor(conn, dictionary=True)
    cur.execute(q('SELECT * FROM users WHERE id = ?'), (session['user_id'],))
    user = cur.fetchone()

    if user['has_voted']:
        flash("You have already voted.")
        conn.close()
        return redirect(url_for('index'))

    cur = get_cursor(conn, dictionary=True)
    cur.execute('SELECT * FROM candidates')
    candidates = cur.fetchall()

    if request.method == 'POST':
        candidate_id = request.form.get('candidate')
        if candidate_id:
            cur = get_cursor(conn)
            cur.execute(q('UPDATE candidates SET votes = votes + 1 WHERE id = ?'), (candidate_id,))
            cur.execute(q('UPDATE users SET has_voted = 1 WHERE id = ?'), (session['user_id'],))
            # Log vote history
            cur.execute(q('INSERT INTO vote_history (user_id, candidate_id, ip_address) VALUES (?, ?, ?)'),
                        (session['user_id'], candidate_id, request.remote_addr))
            conn.commit()
            conn.close()
            flash("Vote submitted successfully.")
            return redirect(url_for('index'))
        else:
            flash("Please select a candidate.")
            conn.close()
            return redirect(url_for('vote'))

    return render_template('vote.html', candidates=candidates)

# Admin dashboard
@app.route('/admin', methods=['GET', 'POST'])
def admin():
    if not session.get('is_admin'):
        return redirect(url_for('login'))

    conn = get_db()

    if request.method == 'POST':
        new_candidate = request.form['name']
        if new_candidate:
            cur = get_cursor(conn)
            cur.execute(q('INSERT INTO candidates (name) VALUES (?)'), (new_candidate,))
            conn.commit()
            flash("Candidate added.")

    cur = get_cursor(conn, dictionary=True)
    cur.execute('SELECT * FROM candidates')
    candidates = cur.fetchall()
    return render_template('admin.html', candidates=candidates)

# Results (admin only)
@app.route('/results')
def results():
    conn = get_db()
    cur = get_cursor(conn, dictionary=True)
    cur.execute('SELECT * FROM candidates ORDER BY votes DESC')
    candidates = cur.fetchall()
    return render_template('results.html', candidates=candidates)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
