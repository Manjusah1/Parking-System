import sqlite3
import os

# Ensure the database folder exists
db_folder = os.path.join(os.path.dirname(__file__), 'database')
os.makedirs(db_folder, exist_ok=True)

# Database path
db_path = os.path.join(db_folder, 'parking.db')

# Connect to SQLite
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Create tables
cursor.execute('''
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL,
    role TEXT NOT NULL
);
''')

cursor.execute('''
CREATE TABLE IF NOT EXISTS parking_slots (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    slot_number TEXT NOT NULL,
    vehicle_type TEXT NOT NULL,
    status TEXT NOT NULL CHECK(status IN ('available', 'occupied')),
    user_id INTEGER,
    entry_time TEXT,
    exit_time TEXT,
    FOREIGN KEY (user_id) REFERENCES users(id)
);
''')

cursor.execute('''
CREATE TABLE IF NOT EXISTS vehicles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    vehicle_number TEXT NOT NULL,
    vehicle_type TEXT NOT NULL,
    entry_time TEXT,
    exit_time TEXT,
    FOREIGN KEY (user_id) REFERENCES users(id)
);
''')

cursor.execute('''
CREATE TABLE IF NOT EXISTS payments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    vehicle_id INTEGER,
    amount REAL,
    payment_time TEXT,
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (vehicle_id) REFERENCES vehicles(id)
);
''')

cursor.execute('''
CREATE TABLE IF NOT EXISTS bookings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    vehicle_id INTEGER,
    slot_id INTEGER,
    entry_time TEXT,
    exit_time TEXT,
    status TEXT CHECK(status IN ('confirmed', 'cancelled', 'completed')) DEFAULT 'confirmed',
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (vehicle_id) REFERENCES vehicles(id),
    FOREIGN KEY (slot_id) REFERENCES parking_slots(id)
);
''')

conn.commit()
conn.close()

print("✅ Database initialized successfully! 'parking.db' created in backend/database/")
