import sqlite3
from werkzeug.security import generate_password_hash

def init_db():
    print("Starting database initialization...")
    
    # Connect to database
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    print("Connected to database successfully!")

    # Create users table
    print("\nCreating users table...")
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            is_admin INTEGER DEFAULT 0,
            has_voted INTEGER DEFAULT 0
        )
    ''')
    print("Users table created successfully!")

    # Create candidates table
    print("\nCreating candidates table...")
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS candidates (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL,
            votes INTEGER DEFAULT 0
        )
    ''')
    print("Candidates table created successfully!")

    # Create admin user
    print("\nCreating admin user...")
    admin_email = 'admin@example.com'
    admin_password = generate_password_hash('admin123')
    
    try:
        cursor.execute('DELETE FROM users WHERE email = ?', (admin_email,))
        cursor.execute('INSERT INTO users (email, password, is_admin) VALUES (?, ?, 1)',
                      (admin_email, admin_password))
        print("Admin user created successfully!")
    except sqlite3.Error as e:
        print(f"Error creating admin user: {e}")

    # Add sample candidates
    print("\nAdding sample candidates...")
    sample_candidates = ['John Doe', 'Jane Smith', 'Bob Johnson']
    
    for candidate in sample_candidates:
        try:
            cursor.execute('DELETE FROM candidates WHERE name = ?', (candidate,))
            cursor.execute('INSERT INTO candidates (name) VALUES (?)', (candidate,))
            print(f"Added candidate: {candidate}")
        except sqlite3.Error as e:
            print(f"Error adding candidate {candidate}: {e}")

    # Commit changes and close connection
    conn.commit()
    print("\nChanges committed to database!")
    conn.close()
    print("Database connection closed.")

    print("\nDatabase initialization completed!")
    print("\nAdmin credentials:")
    print("Email: admin@example.com")
    print("Password: admin123")

if __name__ == '__main__':
    init_db()