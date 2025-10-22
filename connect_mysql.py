import mysql.connector

# Connect to MySQL
db = mysql.connector.connect(
    host="localhost",       # usually localhost
    user="root",            # your MySQL username
    password="", # your MySQL password
    database="online_voting"       # your database name
)

# Create a cursor (for running SQL commands)
cursor = db.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100),
    mobile VARCHAR(100),
    email VARCHAR(100),
    password VARCHAR(100)
)
""")

sql = "INSERT INTO users (name, mobile, email, password) VALUES (%s, %s, %s, %s)"
value = ("name", "mobile", "email", "password")
cursor.execute(sql, value)
db.commit()

cursor.close()
db.close()