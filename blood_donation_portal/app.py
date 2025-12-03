from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError, DuplicateKeyError
import os
import json
import time
from functools import wraps
from config import DevelopmentConfig
import logging
from database_manager import DatabaseManager

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.config.from_object(DevelopmentConfig)

# MongoDB Connection with error handling
def get_mongodb_connection():
    """Initialize MongoDB connection with proper error handling"""
    try:
        client = MongoClient(
            app.config['MONGO_URI'],
            serverSelectionTimeoutMS=5000,  # 5 second timeout
            connectTimeoutMS=5000,
            socketTimeoutMS=5000
        )
        # Test the connection
        client.admin.command('ping')
        db = client[app.config['MONGO_DATABASE']]
        logger.info("Successfully connected to MongoDB")
        return client, db
    except (ConnectionFailure, ServerSelectionTimeoutError) as e:
        logger.error(f"Failed to connect to MongoDB: {e}")
        flash('Database connection failed. Please check your MongoDB server.', 'danger')
        return None, None
    except Exception as e:
        logger.error(f"Unexpected error connecting to MongoDB: {e}")
        flash('Database error occurred. Please try again later.', 'danger')
        return None, None

# Initialize MongoDB connection
client, db = get_mongodb_connection()

# Initialize database manager for export/import functionality
db_manager = DatabaseManager()

if db is None:
    logger.error("Could not establish MongoDB connection. Application may not function properly.")
else:
    users_col = db['users']
    donors_col = db['donors']
    requests_col = db['requests']
    
    # Create indexes for better performance
    try:
        users_col.create_index("email", unique=True)
        donors_col.create_index("phone")
        donors_col.create_index("blood_group")
        donors_col.create_index("city")
        requests_col.create_index("blood_group")
        requests_col.create_index("city")
        logger.info("Database indexes created successfully")
    except Exception as e:
        logger.warning(f"Could not create indexes: {e}")

def export_data_after_change(collection_name):
    """Export data to JSON file after any change"""
    try:
        if db_manager.connect():
            db_manager.export_collection_to_json(collection_name)
            logger.info(f"Data exported to database/{collection_name}.json")
    except Exception as e:
        logger.error(f"Failed to export data: {e}")

# Authentication decorator
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user' not in session:
            flash('Please login to access this page', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        if db is None:
            flash('Database connection error. Please try again later.', 'danger')
            return redirect(url_for('register'))
            
        try:
            name = request.form.get('name')
            email = request.form.get('email')
            password = request.form.get('password')
            
            # Validate input
            if not all([name, email, password]):
                flash('All fields are required', 'danger')
                return redirect(url_for('register'))
            
            # Check if user already exists
            if users_col.find_one({'email': email}):
                flash('Email already registered', 'danger')
                return redirect(url_for('register'))
            
            # Create new user
            users_col.insert_one({
                'name': name,
                'email': email,
                'password': generate_password_hash(password),
                'created_at': time.time()
            })
            # Export updated data to JSON
            export_data_after_change('users')
            flash('Registration successful. Please login.', 'success')
            return redirect(url_for('login'))
            
        except DuplicateKeyError:
            flash('Email already registered', 'danger')
            return redirect(url_for('register'))
        except Exception as e:
            logger.error(f"Registration error: {e}")
            flash('Registration failed. Please try again.', 'danger')
            return redirect(url_for('register'))
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        if db is None:
            flash('Database connection error. Please try again later.', 'danger')
            return redirect(url_for('login'))
            
        try:
            email = request.form.get('email')
            password = request.form.get('password')
            
            # Validate input
            if not all([email, password]):
                flash('Email and password are required', 'danger')
                return redirect(url_for('login'))
            
            user = users_col.find_one({'email': email})
            if user and check_password_hash(user['password'], password):
                session['user'] = {
                    'id': str(user['_id']), 
                    'name': user['name'], 
                    'email': user['email']
                }
                flash('Logged in successfully', 'success')
                return redirect(url_for('dashboard'))
            else:
                flash('Invalid credentials', 'danger')
                
        except Exception as e:
            logger.error(f"Login error: {e}")
            flash('Login failed. Please try again.', 'danger')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('user', None)
    flash('Logged out', 'info')
    return redirect(url_for('index'))

@app.route('/dashboard')
def dashboard():
    if 'user' not in session:
        return redirect(url_for('login'))
    
    if db is None:
        flash('Database connection error. Please try again later.', 'danger')
        return render_template('dashboard.html', user=session['user'], requests=[])
    
    try:
        recent_requests = list(requests_col.find().sort('_id', -1).limit(5))
        return render_template('dashboard.html', user=session['user'], requests=recent_requests)
    except Exception as e:
        logger.error(f"Dashboard error: {e}")
        flash('Error loading dashboard data. Please try again.', 'danger')
        return render_template('dashboard.html', user=session['user'], requests=[])

@app.route('/donors')
@login_required
def donors():
    if db is None:
        flash('Database connection error. Please try again later.', 'danger')
        return render_template('donors.html', donors=[])
    
    try:
        bg = request.args.get('blood_group')
        city = request.args.get('city')
        query = {}
        
        if bg:
            query['blood_group'] = bg.upper()
        if city:
            query['city'] = {'$regex': city, '$options': 'i'}
        
        donors = list(donors_col.find(query))
        return render_template('donors.html', donors=donors)
        
    except Exception as e:
        logger.error(f"Donors search error: {e}")
        flash('Error searching donors. Please try again.', 'danger')
        return render_template('donors.html', donors=[])

@app.route('/add_donor', methods=['GET', 'POST'])
@login_required
def add_donor():
    if request.method == 'POST':
        if db is None:
            flash('Database connection error. Please try again later.', 'danger')
            return redirect(url_for('add_donor'))
        
        try:
            name = request.form.get('name')
            blood_group = request.form.get('blood_group')
            city = request.form.get('city')
            phone = request.form.get('phone')
            notes = request.form.get('notes')
            
            # Validate required fields
            if not all([name, blood_group, city, phone]):
                flash('Name, blood group, city, and phone are required', 'danger')
                return redirect(url_for('add_donor'))
            
            # Check if donor with same phone already exists
            if donors_col.find_one({'phone': phone}):
                flash('A donor with this phone number already exists', 'danger')
                return redirect(url_for('add_donor'))
            
            data = {
                'name': name,
                'blood_group': blood_group.upper(),
                'city': city,
                'phone': phone,
                'notes': notes or '',
                'created_at': time.time(),
                'created_by': session['user']['id']
            }
            
            donors_col.insert_one(data)
            # Export updated data to JSON
            export_data_after_change('donors')
            flash('Donor added successfully', 'success')
            return redirect(url_for('donors'))
            
        except Exception as e:
            logger.error(f"Add donor error: {e}")
            flash('Failed to add donor. Please try again.', 'danger')
            return redirect(url_for('add_donor'))
    
    return render_template('add_donor.html')

@app.route('/request_blood', methods=['GET', 'POST'])
@login_required
def request_blood():
    if request.method == 'POST':
        if db is None:
            flash('Database connection error. Please try again later.', 'danger')
            return redirect(url_for('request_blood'))
        
        try:
            patient_name = request.form.get('patient_name')
            blood_group = request.form.get('blood_group')
            city = request.form.get('city')
            hospital = request.form.get('hospital')
            contact = request.form.get('contact')
            notes = request.form.get('notes')
            
            # Validate required fields
            if not all([patient_name, blood_group, city, hospital, contact]):
                flash('Patient name, blood group, city, hospital, and contact are required', 'danger')
                return redirect(url_for('request_blood'))
            
            data = {
                'patient_name': patient_name,
                'blood_group': blood_group.upper(),
                'city': city,
                'hospital': hospital,
                'contact': contact,
                'notes': notes or '',
                'created_at': time.time(),
                'requested_by': session['user']['id'],
                'status': 'active'
            }
            
            requests_col.insert_one(data)
            # Export updated data to JSON
            export_data_after_change('requests')
            flash('Blood request posted successfully. Please check donors page.', 'success')
            return redirect(url_for('dashboard'))
            
        except Exception as e:
            logger.error(f"Blood request error: {e}")
            flash('Failed to post blood request. Please try again.', 'danger')
            return redirect(url_for('request_blood'))
    
    return render_template('request_blood.html')

# Health check endpoint
@app.route('/health')
def health_check():
    """Health check endpoint to verify MongoDB connection"""
    try:
        if db is None:
            return jsonify({
                'status': 'error',
                'message': 'MongoDB connection not available',
                'database': 'disconnected'
            }), 503
        
        # Test database connection
        db.command('ping')
        
        # Get collection counts
        user_count = users_col.count_documents({})
        donor_count = donors_col.count_documents({})
        request_count = requests_col.count_documents({})
        
        return jsonify({
            'status': 'healthy',
            'message': 'All systems operational',
            'database': 'connected',
            'collections': {
                'users': user_count,
                'donors': donor_count,
                'requests': request_count
            }
        }), 200
        
    except Exception as e:
        logger.error(f"Health check error: {e}")
        return jsonify({
            'status': 'error',
            'message': str(e),
            'database': 'error'
        }), 503

# Data export/import routes
@app.route('/export_data')
@login_required
def export_data():
    """Export all data to JSON files"""
    try:
        if db_manager.connect():
            if db_manager.export_all_collections():
                flash('All data exported successfully to database folder', 'success')
            else:
                flash('Some data export failed', 'warning')
        else:
            flash('Database connection failed', 'danger')
    except Exception as e:
        logger.error(f"Export error: {e}")
        flash('Export failed', 'danger')
    
    return redirect(url_for('dashboard'))

@app.route('/import_data')
@login_required
def import_data():
    """Import all data from JSON files"""
    try:
        if db_manager.connect():
            if db_manager.import_all_collections():
                flash('All data imported successfully from database folder', 'success')
            else:
                flash('Some data import failed', 'warning')
        else:
            flash('Database connection failed', 'danger')
    except Exception as e:
        logger.error(f"Import error: {e}")
        flash('Import failed', 'danger')
    
    return redirect(url_for('dashboard'))

@app.route('/backup_data')
@login_required
def backup_data():
    """Create a backup of all data"""
    try:
        if db_manager.connect():
            backup_path = db_manager.create_backup()
            flash(f'Backup created successfully at {backup_path}', 'success')
        else:
            flash('Database connection failed', 'danger')
    except Exception as e:
        logger.error(f"Backup error: {e}")
        flash('Backup failed', 'danger')
    
    return redirect(url_for('dashboard'))

if __name__ == '__main__':
    # Insert sample donors if none exist and database is connected
    if db is not None and donors_col.count_documents({}) == 0:
        sample = []
        try:
            path = os.path.join(os.path.dirname(__file__), 'database', 'donors.json')
            with open(path, 'r') as f:
                sample = json.load(f)
                # Add timestamps to sample data
                for donor in sample:
                    donor['created_at'] = time.time()
                    donor['created_by'] = 'system'
        except Exception as e:
            logger.warning(f"Could not load sample data from file: {e}")
            sample = [
                {"name":"Asha Patel","blood_group":"A+","city":"Ahmedabad","phone":"+91-9876500001","notes":"Available weekdays","created_at":time.time(),"created_by":"system"},
                {"name":"Ravi Kumar","blood_group":"B+","city":"Mumbai","phone":"+91-9876500002","notes":"Prefer calls after 6pm","created_at":time.time(),"created_by":"system"},
                {"name":"Sana Sheikh","blood_group":"O-","city":"Delhi","phone":"+91-9876500003","notes":"Can donate in emergency","created_at":time.time(),"created_by":"system"},
                {"name":"Karan Mehta","blood_group":"AB+","city":"Pune","phone":"+91-9876500004","notes":"","created_at":time.time(),"created_by":"system"}
            ]
        
        if sample:
            try:
                donors_col.insert_many(sample)
                logger.info(f'Inserted {len(sample)} sample donors')
            except Exception as e:
                logger.error(f"Failed to insert sample donors: {e}")

    # Run the application
    logger.info(f"Starting Blood Donation Portal on {app.config['HOST']}:{app.config['PORT']}")
    app.run(
        host=app.config['HOST'],
        port=app.config['PORT'],
        debug=app.config['DEBUG']
    )
