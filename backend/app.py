from validate_card import validate_debit_card_details
from validate_car import validate_old_indian_car_number
from validate_bike import validate_indian_plate
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import sqlite3
import os
import sys
from datetime import datetime, timedelta
import hashlib
import secrets
import re

# Add current directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


# Initialize Flask app
app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Database setup


def init_db():
    conn = sqlite3.connect('backend/database/parking.db')
    cursor = conn.cursor()

    # Create users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id VARCHAR(20) UNIQUE NOT NULL,
            name VARCHAR(100) NOT NULL,
            mobile VARCHAR(15) NOT NULL,
            address TEXT NOT NULL,
            department VARCHAR(50) NOT NULL,
            university_id VARCHAR(20) UNIQUE NOT NULL,
            email VARCHAR(100) UNIQUE NOT NULL,
            password_hash VARCHAR(255) NOT NULL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Create bookings table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS bookings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            booking_id VARCHAR(20) UNIQUE NOT NULL,
            user_id VARCHAR(20) NOT NULL,
            vehicle_type VARCHAR(10) NOT NULL,
            vehicle_number VARCHAR(20) NOT NULL,
            entry_time DATETIME NOT NULL,
            exit_time DATETIME NOT NULL,
            duration_hours INTEGER NOT NULL,
            cost DECIMAL(10,2) NOT NULL,
            payment_status VARCHAR(20) DEFAULT 'pending',
            status VARCHAR(20) DEFAULT 'confirmed',
            qr_code TEXT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Create parking slots table - drop if exists to recreate with unique constraint
    cursor.execute('DROP TABLE IF EXISTS parking_slots')
    cursor.execute('''
        CREATE TABLE parking_slots (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            slot_number VARCHAR(10) NOT NULL UNIQUE,
            vehicle_type VARCHAR(10) NOT NULL,
            status VARCHAR(20) DEFAULT 'available',
            current_booking_id VARCHAR(20)
        )
    ''')

    # Insert sample bike slots
    for i in range(1, 51):
        cursor.execute(
            'INSERT OR IGNORE INTO parking_slots (slot_number, vehicle_type) VALUES (?, ?)',
            (f'B{i:02d}', 'bike')
        )

    # Insert sample car slots
    for i in range(1, 31):
        cursor.execute(
            'INSERT OR IGNORE INTO parking_slots (slot_number, vehicle_type) VALUES (?, ?)',
            (f'C{i:02d}', 'car')
        )

    conn.commit()
    conn.close()

# Password hashing


def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

# Generate unique IDs


def generate_booking_id():
    return 'BK' + secrets.token_hex(4).upper()

# API Routes


@app.route('/api/register', methods=['POST'])
def register():
    data = request.json

    # Validation
    errors = []

    # Name validation (alphabets only)
    if 'name' in data:
        if not re.match(r'^[A-Za-z\s]+$', data['name']):
            errors.append('Name must contain only alphabets and spaces')

    # Mobile validation (10 digits)
    if 'mobile' in data:
        if not re.match(r'^\d{10}$', data['mobile']):
            errors.append('Mobile number must be exactly 10 digits')

    # University ID validation (alphanumeric only)
    if 'university_id' in data or 'universityId' in data:
        university_id = data.get('university_id') or data.get('universityId')
        if not re.match(r'^[A-Za-z0-9]+$', university_id):
            errors.append('University ID must be alphanumeric only')

    # Email validation
    if 'email' in data:
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(email_pattern, data['email']):
            errors.append('Invalid email format')

    # Password validation (min 8 chars, 1 uppercase, 1 lowercase, 1 special)
    if 'password' in data:
        password = data['password']
        if len(password) < 8:
            errors.append('Password must be at least 8 characters long')
        if not re.search(r'[A-Z]', password):
            errors.append(
                'Password must contain at least one uppercase letter')
        if not re.search(r'[a-z]', password):
            errors.append(
                'Password must contain at least one lowercase letter')
        if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
            errors.append(
                'Password must contain at least one special character')

    if errors:
        return jsonify({
            'success': False,
            'message': 'Validation errors',
            'errors': errors
        }), 400

    conn = sqlite3.connect('backend/database/parking.db')
    cursor = conn.cursor()

    try:
        password_hash = hash_password(data['password'])

        # Handle both 'university_id' and 'universityId' field names
        university_id = data.get('university_id') or data.get('universityId')

        # Use email as user_id
        cursor.execute('''
            INSERT INTO users (user_id, name, mobile, address, department, university_id, email, password_hash)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            data['email'],
            data['name'],
            data['mobile'],
            data['address'],
            data['department'],
            university_id,
            data['email'],
            password_hash
        ))

        conn.commit()
        return jsonify({
            'success': True,
            'message': 'Registration successful'
        })

    except sqlite3.IntegrityError as e:
        return jsonify({
            'success': False,
            'message': 'Email or University ID already exists'
        }), 400

    finally:
        conn.close()


@app.route('/api/login', methods=['POST'])
def login():
    data = request.json

    conn = sqlite3.connect('backend/database/parking.db')
    cursor = conn.cursor()

    # Login with email and password
    email = data.get('email')
    password = data.get('password')

    cursor.execute('''
        SELECT user_id, name, email FROM users 
        WHERE email = ? AND password_hash = ?
    ''', (email, hash_password(password)))

    user = cursor.fetchone()
    conn.close()

    if user:
        return jsonify({
            'success': True,
            'user': {
                'userid': user[0],
                'name': user[1],
                'email': user[2]
            }
        })
    else:
        return jsonify({
            'success': False,
            'message': 'Invalid email or password'
        }), 401


@app.route('/api/check-availability', methods=['POST'])
def check_availability():
    data = request.json

    conn = sqlite3.connect('backend/database/parking.db')
    cursor = conn.cursor()

    # Count available slots for vehicle type
    cursor.execute('''
        SELECT COUNT(*) FROM parking_slots 
        WHERE vehicle_type = ? AND status = 'available'
    ''', (data['vehicle_type'],))

    available_slots = cursor.fetchone()[0]
    conn.close()

    return jsonify({
        'available_slots': available_slots,
        'vehicle_type': data['vehicle_type']
    })


@app.route('/api/book-slot', methods=['POST'])
def book_slot():
    data = request.json

    # Validate vehicle number based on vehicle type
    vehicle_type = data.get('vehicle_type')
    vehicle_number = data.get('vehicle_number')

    if vehicle_type == 'bike':
        if not validate_indian_plate(vehicle_number):
            return jsonify({
                'success': False,
                'message': 'Invalid bike number plate format. Expected format: MH 03 AA 4567 or MH03AA4567'
            }), 400
    elif vehicle_type == 'car':
        if not validate_old_indian_car_number(vehicle_number):
            return jsonify({
                'success': False,
                'message': 'Invalid car number plate format. Expected format: GJ 03 AY 1097 or GJ03AY1097'
            }), 400

    conn = sqlite3.connect('backend/database/parking.db')
    cursor = conn.cursor()

    try:
        # Find an available slot
        cursor.execute('''
            SELECT slot_number FROM parking_slots 
            WHERE vehicle_type = ? AND status = 'available'
            LIMIT 1
        ''', (vehicle_type,))

        slot = cursor.fetchone()
        if not slot:
            return jsonify({
                'success': False,
                'message': 'No available slots for this vehicle type'
            }), 400

        slot_number = slot[0]
        booking_id = generate_booking_id()

        # Calculate cost
        rate = 20 if data['vehicle_type'] == 'bike' else 30
        cost = data['duration_hours'] * rate

        # Insert booking
        cursor.execute('''
            INSERT INTO bookings (booking_id, user_id, vehicle_type, vehicle_number, 
                                entry_time, exit_time, duration_hours, cost, qr_code, payment_status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'paid')
        ''', (
            booking_id,
            data['user_id'],
            data['vehicle_type'],
            data['vehicle_number'],
            data['entry_time'],
            data['exit_time'],
            data['duration_hours'],
            cost,
            f'QR_{booking_id}'
        ))

        # Update slot status to occupied
        cursor.execute('''
            UPDATE parking_slots 
            SET status = 'occupied', current_booking_id = ?
            WHERE slot_number = ?
        ''', (booking_id, slot_number))

        conn.commit()

        return jsonify({
            'success': True,
            'booking_id': booking_id,
            'cost': cost,
            'qr_code': f'QR_{booking_id}',
            'slot_number': slot_number
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500

    finally:
        conn.close()


@app.route('/api/user-bookings/<user_id>')
def get_user_bookings(user_id):
    conn = sqlite3.connect('backend/database/parking.db')
    cursor = conn.cursor()

    try:
        # Check if created_at column exists, otherwise order by id
        cursor.execute("PRAGMA table_info(bookings)")
        columns = [col[1] for col in cursor.fetchall()]
        order_by = 'created_at DESC' if 'created_at' in columns else 'id DESC'

        cursor.execute(f'''
            SELECT * FROM bookings 
            WHERE user_id = ? 
            ORDER BY {order_by}
        ''', (user_id,))

        bookings = cursor.fetchall()

        # Convert to list of dictionaries
        booking_list = []
        for booking in bookings:
            booking_dict = {
                'id': booking[0],
                'booking_id': booking[1],
                'user_id': booking[2],
                'vehicle_type': booking[3],
                'vehicle_number': booking[4],
                'entry_time': booking[5],
                'exit_time': booking[6],
                'duration_hours': booking[7],
                'cost': float(booking[8]),
                'payment_status': booking[9],
                'status': booking[10],
                'qr_code': booking[11]
            }
            # Only add created_at if it exists
            if len(booking) > 12:
                booking_dict['created_at'] = booking[12]
            booking_list.append(booking_dict)

        return jsonify(booking_list)

    except Exception as e:
        return jsonify({'error': str(e)}), 500

    finally:
        conn.close()


@app.route('/api/validate-payment', methods=['POST'])
def validate_payment():
    data = request.json

    card_number = data.get('card_number', '').strip()
    cvv = data.get('cvv', '').strip()
    name = data.get('card_name', '').strip()
    expiry_date = data.get('expiry_date', '').strip()

    # Validate card details
    is_card_valid, is_cvv_valid, is_name_valid, is_expiry_valid = validate_debit_card_details(
        card_number, cvv, name, expiry_date)

    errors = []
    if not is_card_valid:
        errors.append(
            'Invalid card number. Use a valid 16-digit Visa, Mastercard, or RuPay card')
    if not is_cvv_valid:
        errors.append('Invalid CVV. CVV must be exactly 3 digits')
    if not is_name_valid:
        errors.append(
            'Invalid name. Name can only contain alphabets and spaces')
    if not is_expiry_valid:
        errors.append(
            'Invalid expiry date. Use MM/YY format and ensure it is not expired')

    if errors:
        return jsonify({
            'success': False,
            'message': 'Payment validation failed',
            'errors': errors
        }), 400

    return jsonify({
        'success': True,
        'message': 'Card details validated successfully'
    })


@app.route('/api/dashboard-stats')
def dashboard_stats():
    conn = sqlite3.connect('backend/database/parking.db')
    cursor = conn.cursor()

    # Available slots
    cursor.execute(
        "SELECT COUNT(*) FROM parking_slots WHERE vehicle_type = 'bike' AND status = 'available'")
    bike_slots = cursor.fetchone()[0]

    cursor.execute(
        "SELECT COUNT(*) FROM parking_slots WHERE vehicle_type = 'car' AND status = 'available'")
    car_slots = cursor.fetchone()[0]

    # Active bookings today
    cursor.execute(
        "SELECT COUNT(*) FROM bookings WHERE DATE(entry_time) = DATE('now') AND status = 'confirmed'")
    active_bookings = cursor.fetchone()[0]

    conn.close()

    return jsonify({
        'bike_slots': bike_slots,
        'car_slots': car_slots,
        'active_bookings': active_bookings
    })

# Serve frontend


@app.route('/')
def serve_frontend():
    return send_from_directory('../frontend', 'index.html')


@app.route('/<path:path>')
def serve_static(path):
    return send_from_directory('../frontend', path)


# Initialize database on module load
os.makedirs('backend/database', exist_ok=True)
init_db()

if __name__ == '__main__':
    # Create database directory if it doesn't exist
    os.makedirs('backend/database', exist_ok=True)

    # Initialize database
    init_db()

    print("🚀 University Parking System Starting...")
    print("📊 Database initialized with:")
    print("   - 50 Bike slots")
    print("   - 30 Car slots")
    print("🌐 Server running at: http://localhost:5000")
    print("💡 Press Ctrl+C to stop the server")

    # Run Flask app
    app.run(debug=True, port=5000)
