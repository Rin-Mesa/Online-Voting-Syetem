import sqlite3
from connect import init_db

def test_db_connection():
    try:
        init_db()
        # Connect to the database
        conn = sqlite3.connect('online-voting.db')
        cursor = conn.cursor()
        
        # Test users table
        cursor.execute('SELECT * FROM users')
        users = cursor.fetchall()
        print("Users in database:")
        for user in users:
            print(f"User ID: {user[0]}, Email: {user[1]}, Is Admin: {user[3]}, Has Voted: {user[4]}")
        
        print("\n" + "="*50 + "\n")
        
        # Test candidates table
        cursor.execute('SELECT * FROM candidates')
        candidates = cursor.fetchall()
        print("Candidates in database:")
        for candidate in candidates:
            print(f"ID: {candidate[0]}, Name: {candidate[1]}, Votes: {candidate[2]}")
        
        conn.close()
        print("\nDatabase connection test successful!")
        
    except sqlite3.Error as e:
        print(f"Database error: {e}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == '__main__':
    test_db_connection()