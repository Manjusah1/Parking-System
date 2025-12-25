# University Parking Management System

A web-based parking management system for universities that allows students and staff to book parking slots for their vehicles online. The system includes user registration, authentication, real-time slot availability checking, vehicle number validation, payment processing, and booking history management.

## 🚀 Features

- **User Management**
  - User registration with comprehensive validation
  - Email and password-based authentication
  - Secure password hashing (SHA256)

- **Parking Slot Management**
  - Real-time availability checking for bike and car slots
  - Automatic slot allocation (50 bike slots, 30 car slots)
  - Slot status tracking (available/occupied)

- **Booking System**
  - Easy slot booking with entry and exit time selection
  - Vehicle number validation (Indian format)
  - Cost calculation (₹20/hour for bikes, ₹30/hour for cars)
  - QR code generation for bookings

- **Payment Integration**
  - Multiple payment methods (Credit/Debit Card, UPI)
  - Card details validation (Visa, Mastercard, RuPay)
  - UPI ID validation
  - Payment processing validation

- **User Dashboard**
  - View active bookings
  - Booking history
  - Statistics (total spent, active bookings)
  - Real-time slot availability

## 🛠️ Technology Stack

- **Frontend**: HTML5, CSS3, JavaScript (Vanilla JS)
- **Backend**: Python 3, Flask (REST API)
- **Database**: SQLite
- **Validation**: Python modules with Regex patterns
- **Architecture**: Client-Server (RESTful API)

## 📋 Prerequisites

Before running the application, ensure you have:

- Python 3.7 or higher installed
- pip (Python package installer)
- A modern web browser (Chrome, Firefox, Edge, etc.)

## 📦 Installation

1. **Clone or download the project**
   ```bash
   cd parking_project
   ```

2. **Create a virtual environment (recommended)**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r backend/requirements.txt
   ```

   Or let the application install them automatically when you run it.

## 🏃 Running the Application

### Option 1: Using the run script (Recommended)

```bash
python3 run.py
```

The script will:
- Check for required dependencies
- Offer to install them if missing
- Initialize the database automatically
- Start the Flask development server

### Option 2: Manual execution

```bash
cd backend
python3 app.py
```

### Access the Application

Once the server starts, open your web browser and navigate to:

```
http://localhost:5000
```

The application will be available at this address. Press `Ctrl+C` to stop the server.

## 📁 Project Structure

```
parking_project/
├── backend/
│   ├── app.py                 # Main Flask application and API routes
│   ├── init_db.py            # Database initialization script
│   ├── requirements.txt      # Python dependencies
│   ├── validate_bike.py      # Bike number plate validation
│   ├── validate_car.py       # Car number plate validation
│   ├── validate_card.py      # Payment card validation
│   └── database/
│       └── parking.db        # SQLite database (created automatically)
│
├── frontend/
│   ├── index.html            # Main frontend file (Single Page Application)
│   ├── assets/
│   │   ├── style.css         # Stylesheet (if separate)
│   │   └── script.js         # JavaScript (if separate)
│   └── [other HTML files]    # Additional HTML files (if any)
│
├── run.py                    # Main runner script
├── project_workflow.md       # Detailed workflow documentation
└── README.md                 # This file
```

## 🔌 API Endpoints

### Authentication
- `POST /api/register` - Register a new user
- `POST /api/login` - Authenticate user

### Parking Slots
- `POST /api/check-availability` - Check available slots for vehicle type
- `POST /api/book-slot` - Create a new booking

### User Data
- `GET /api/user-bookings/<user_id>` - Get all bookings for a user
- `GET /api/dashboard-stats` - Get system statistics

### Payment
- `POST /api/validate-payment` - Validate payment card details

### Static Files
- `GET /` - Serve frontend HTML
- `GET /<path>` - Serve static frontend files

For detailed API documentation, see `project_workflow.md`.

## 💻 Usage Guide

### 1. Registration

1. Click on "Register" button on the home page
2. Fill in the registration form:
   - **Name**: Only alphabets and spaces
   - **Mobile**: Exactly 10 digits
   - **Address**: Your address
   - **Department**: Select from dropdown (includes "Other")
   - **University ID**: Alphanumeric only
   - **Email**: Valid email format
   - **Password**: Minimum 8 characters with:
     - At least 1 uppercase letter
     - At least 1 lowercase letter
     - At least 1 special character
3. Click "Register"
4. You'll be redirected to the login page upon successful registration

### 2. Login

1. Enter your registered email and password
2. Click "Login"
3. You'll be redirected to the dashboard upon successful login

### 3. Booking a Slot

1. Click on "Book Slot" in the navigation
2. Fill in the booking form:
   - **Vehicle Type**: Select Bike or Car
   - **Vehicle Number**: 
     - Bike format: `MH 03 AA 4567` or `MH03AA4567`
     - Car format: `GJ 03 AY 1097` or `GJ03AY1097`
   - **Entry Time**: Select when you'll enter
   - **Exit Time**: Select when you'll exit (must be after entry time)
3. Click "Check Availability & Proceed to Payment"
4. Review the booking details and cost

### 4. Payment

1. Select payment method (Card or UPI)
2. Enter payment details:
   - **For Card**: Card number, Name on card, Expiry date (MM/YY), CVV
   - **For UPI**: UPI ID (e.g., `username@paytm`)
3. Click "Pay Now"
4. Your booking will be confirmed and a QR code will be generated

### 5. View Booking History

1. Click on "History" in the navigation
2. View all your past and current bookings
3. Active bookings are highlighted in green
4. Expired bookings are highlighted in red

## ✅ Validation Rules

### Registration Validation

- **Name**: Only alphabets and spaces allowed
- **Mobile**: Exactly 10 digits
- **Email**: Valid email format (e.g., `user@example.com`)
- **University ID**: Alphanumeric characters only
- **Password**: 
  - Minimum 8 characters
  - At least 1 uppercase letter (A-Z)
  - At least 1 lowercase letter (a-z)
  - At least 1 special character (!@#$%^&*(),.?":{}|<>)

### Vehicle Number Validation

- **Bike**: Format `MH 03 AA 4567` or `MH03AA4567`
  - 2 state letters + 1-2 district digits + 1-3 series letters + 4 digits
- **Car**: Format `GJ 03 AY 1097` or `GJ03AY1097`
  - 2 state letters + 1-2 district digits + 1-2 series letters + 4 digits

### Payment Validation

- **Card Number**: 16 digits (Visa: starts with 4, Mastercard: 51-55, RuPay: starts with 6)
- **CVV**: Exactly 3 digits
- **Card Name**: Only alphabets and spaces
- **Expiry Date**: MM/YY format (e.g., `12/25`), must not be expired
- **UPI ID**: Format `username@upi` (e.g., `john@paytm`)

## 🗄️ Database Schema

The application uses SQLite database with three main tables:

### Users Table
Stores user account information (email, password hash, personal details)

### Bookings Table
Stores booking records (booking_id, vehicle details, timings, cost, payment status)

### Parking Slots Table
Stores parking slot inventory (50 bike slots, 30 car slots)
- Status: `available` or `occupied`
- Linked to current booking when occupied

For detailed schema, see `project_workflow.md`.

## 🔐 Security Features

- Password hashing using SHA256 (never stored in plain text)
- SQL injection prevention through parameterized queries
- Input validation on both client and server side
- CORS enabled for cross-origin requests

## 🐛 Troubleshooting

### Database errors
- The database is created automatically on first run
- If you encounter database errors, delete `backend/database/parking.db` and restart the application

### Port already in use
- The default port is 5000
- If port 5000 is busy, modify `run.py` or `backend/app.py` to use a different port

### Module not found errors
- Ensure all dependencies are installed: `pip install -r backend/requirements.txt`
- Verify you're using Python 3.7 or higher

### Import errors
- Make sure you're running the application from the `parking_project` directory
- Use `python3 run.py` for automatic path configuration

## 📚 Documentation

### System Workflow Diagram

![Parking Management System Workflow](flowchart.png)

The flowchart above illustrates the end-to-end workflow of the system, showing the user journey from registration/login through booking and payment processing.

- **Detailed Workflow**: See `project_workflow.md` for comprehensive end-to-end workflow documentation
- **API Documentation**: API endpoints and request/response formats are documented in `project_workflow.md`

## 🚧 Future Enhancements

Potential features for future versions:
- Actual QR code image generation
- Payment gateway integration
- Slot selection from visual map
- Booking extension functionality
- Admin panel for slot management
- Email notifications for bookings
- Automatic slot release on expiry
- JWT-based authentication

## 👥 Contributing

This is a university project. For contributions or suggestions, please contact the project maintainers.

## 📄 License

This project is developed for educational purposes as part of a university assignment.

## 🆘 Support

For issues or questions:
1. Check the `project_workflow.md` for detailed documentation
2. Review the troubleshooting section above
3. Ensure all prerequisites are met
4. Verify the installation steps were followed correctly

---

**Developed for University Parking Management**

*Last Updated: 2025*

