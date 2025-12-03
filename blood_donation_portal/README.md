# Blood Donation Portal

A Flask-based web application for managing blood donation requests and connecting donors with patients in need.

## Features

- **User Authentication**: Secure registration and login system
- **Donor Management**: Add, search, and manage blood donors
- **Blood Requests**: Post and manage blood donation requests
- **Search Functionality**: Filter donors by blood group and location
- **MongoDB Integration**: Robust database operations with error handling
- **Responsive Design**: Modern, mobile-friendly interface

## Prerequisites

- Python 3.7 or higher
- MongoDB server (local or cloud)
- pip (Python package installer)

## Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd blood_donation_portal
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   
   # On Windows
   venv\Scripts\activate
   
   # On macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up MongoDB**
   
   **Option A: Local MongoDB**
   - Install MongoDB Community Server
   - Start MongoDB service
   - Default connection: `mongodb://localhost:27017/`

   **Option B: MongoDB Atlas (Cloud)**
   - Create a free account at [MongoDB Atlas](https://www.mongodb.com/atlas)
   - Create a cluster and get connection string
   - Update `MONGO_URI` in your environment variables

5. **Configure environment variables**
   
   Copy `.env.example` to `.env` and update the values:
   ```bash
   cp .env.example .env
   ```
   
   Edit `.env` file:
   ```env
   FLASK_SECRET_KEY=your_secret_key_here_change_in_production
   FLASK_DEBUG=True
   FLASK_HOST=127.0.0.1
   FLASK_PORT=5000
   MONGO_URI=mongodb://localhost:27017/
   MONGO_DATABASE=blood_portal
   ```

## Running the Application

1. **Start MongoDB** (if using local installation)
   ```bash
   # On Windows
   net start MongoDB
   
   # On macOS (using Homebrew)
   brew services start mongodb-community
   
   # On Linux
   sudo systemctl start mongod
   ```

2. **Run the Flask application**
   ```bash
   python app.py
   ```

3. **Access the application**
   - Open your browser and go to `http://localhost:5000`
   - Register a new account or use existing credentials

## API Endpoints

- `GET /` - Home page
- `GET /register` - Registration form
- `POST /register` - Create new user account
- `GET /login` - Login form
- `POST /login` - User authentication
- `GET /dashboard` - User dashboard
- `GET /donors` - List/search donors
- `GET /add_donor` - Add donor form
- `POST /add_donor` - Create new donor
- `GET /request_blood` - Blood request form
- `POST /request_blood` - Create blood request
- `GET /health` - Health check endpoint

## Database Schema

### Users Collection
```json
{
  "_id": "ObjectId",
  "name": "string",
  "email": "string",
  "password": "hashed_string",
  "created_at": "timestamp"
}
```

### Donors Collection
```json
{
  "_id": "ObjectId",
  "name": "string",
  "blood_group": "string",
  "city": "string",
  "phone": "string",
  "notes": "string",
  "created_at": "timestamp",
  "created_by": "string"
}
```

### Requests Collection
```json
{
  "_id": "ObjectId",
  "patient_name": "string",
  "blood_group": "string",
  "city": "string",
  "hospital": "string",
  "contact": "string",
  "notes": "string",
  "created_at": "timestamp",
  "requested_by": "string",
  "status": "string"
}
```

## Health Check

The application includes a health check endpoint at `/health` that returns:
- Database connection status
- Collection document counts
- System status

Example response:
```json
{
  "status": "healthy",
  "message": "All systems operational",
  "database": "connected",
  "collections": {
    "users": 5,
    "donors": 12,
    "requests": 3
  }
}
```

## Error Handling

The application includes comprehensive error handling for:
- MongoDB connection failures
- Database operation errors
- Input validation
- Authentication errors
- Network timeouts

## Security Features

- Password hashing using Werkzeug
- Session management
- Input validation
- SQL injection prevention (MongoDB)
- Secure session cookies

## Development

### Project Structure
```
blood_donation_portal/
├── app.py                 # Main Flask application
├── config.py              # Configuration management
├── requirements.txt       # Python dependencies
├── .env.example          # Environment variables template
├── README.md             # This file
├── database/
│   └── donors.json       # Sample donor data
├── static/
│   ├── css/              # Stylesheets
│   ├── js/               # JavaScript files
│   └── image/             # Images
└── templates/
    ├── index.html         # Home page
    ├── login.html         # Login form
    ├── register.html      # Registration form
    ├── dashboard.html     # User dashboard
    ├── donors.html        # Donors listing
    ├── add_donor.html     # Add donor form
    └── request_blood.html # Blood request form
```

### Adding New Features

1. Create new routes in `app.py`
2. Add corresponding templates in `templates/`
3. Update static files as needed
4. Test with the health check endpoint

## Troubleshooting

### Common Issues

1. **MongoDB Connection Error**
   - Ensure MongoDB is running
   - Check connection string in `.env`
   - Verify network connectivity

2. **Import Errors**
   - Activate virtual environment
   - Install dependencies: `pip install -r requirements.txt`

3. **Port Already in Use**
   - Change `FLASK_PORT` in `.env`
   - Or kill existing process on port 5000

### Logs

The application logs important events and errors. Check the console output for:
- Database connection status
- Sample data insertion
- Error messages
- Health check results

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is open source and available under the MIT License.
