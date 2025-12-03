#!/usr/bin/env python3
"""
Startup script for Blood Donation Portal
Handles MongoDB connection, data import, and starts the Flask application
"""

import os
import sys
import time
import subprocess
from database_manager import DatabaseManager
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def check_mongodb_running():
    """Check if MongoDB is running"""
    try:
        from pymongo import MongoClient
        client = MongoClient('mongodb://localhost:27017/', serverSelectionTimeoutMS=3000)
        client.admin.command('ping')
        logger.info("✅ MongoDB is running")
        return True
    except Exception as e:
        logger.error(f"❌ MongoDB is not running: {e}")
        return False

def start_mongodb_service():
    """Start MongoDB service on Windows"""
    try:
        logger.info("🔄 Starting MongoDB service...")
        result = subprocess.run(['net', 'start', 'MongoDB'], 
                              capture_output=True, text=True, shell=True)
        if result.returncode == 0:
            logger.info("✅ MongoDB service started successfully")
            time.sleep(3)  # Wait for service to fully start
            return True
        else:
            logger.error(f"❌ Failed to start MongoDB service: {result.stderr}")
            return False
    except Exception as e:
        logger.error(f"❌ Error starting MongoDB service: {e}")
        return False

def setup_database():
    """Setup database and import initial data"""
    logger.info("🗄️  Setting up database...")
    
    db_manager = DatabaseManager()
    
    if not db_manager.connect():
        logger.error("❌ Failed to connect to MongoDB")
        return False
    
    # Check if database folder has JSON files
    database_folder = 'database'
    json_files = [f for f in os.listdir(database_folder) if f.endswith('.json')]
    
    if json_files:
        logger.info(f"📁 Found {len(json_files)} JSON files in database folder")
        logger.info("🔄 Importing data from JSON files...")
        
        if db_manager.import_all_collections():
            logger.info("✅ Data imported successfully from JSON files")
        else:
            logger.warning("⚠️  Some data import failed")
    else:
        logger.info("📁 No JSON files found in database folder")
        logger.info("🔄 Creating initial sample data...")
        
        # Create sample data
        sample_donors = [
            {"name":"Asha Patel","blood_group":"A+","city":"Ahmedabad","phone":"+91-9876500001","notes":"Available weekdays","created_at":time.time(),"created_by":"system"},
            {"name":"Ravi Kumar","blood_group":"B+","city":"Mumbai","phone":"+91-9876500002","notes":"Prefer calls after 6pm","created_at":time.time(),"created_by":"system"},
            {"name":"Sana Sheikh","blood_group":"O-","city":"Delhi","phone":"+91-9876500003","notes":"Can donate in emergency","created_at":time.time(),"created_by":"system"},
            {"name":"Karan Mehta","blood_group":"AB+","city":"Pune","phone":"+91-9876500004","notes":"","created_at":time.time(),"created_by":"system"}
        ]
        
        try:
            db_manager.db['donors'].insert_many(sample_donors)
            logger.info("✅ Sample donors created")
        except Exception as e:
            logger.error(f"❌ Failed to create sample data: {e}")
    
    # Export current data to JSON files
    logger.info("💾 Exporting current data to JSON files...")
    if db_manager.export_all_collections():
        logger.info("✅ Data exported to JSON files")
    else:
        logger.warning("⚠️  Some data export failed")
    
    return True

def start_flask_app():
    """Start the Flask application"""
    logger.info("🚀 Starting Flask application...")
    
    try:
        # Import and run the Flask app
        from app import app
        logger.info("🌐 Blood Donation Portal is starting...")
        logger.info("📍 Access the application at: http://localhost:5000")
        logger.info("🔍 Health check available at: http://localhost:5000/health")
        logger.info("⏹️  Press Ctrl+C to stop the application")
        
        app.run(
            host='127.0.0.1',
            port=5000,
            debug=True
        )
        
    except KeyboardInterrupt:
        logger.info("👋 Application stopped by user")
    except Exception as e:
        logger.error(f"❌ Error starting Flask application: {e}")
        return False
    
    return True

def main():
    """Main startup function"""
    print("🩸 Blood Donation Portal - Startup Script")
    print("=" * 50)
    
    # Step 1: Check MongoDB
    if not check_mongodb_running():
        logger.info("🔄 Attempting to start MongoDB service...")
        if not start_mongodb_service():
            logger.error("❌ Could not start MongoDB. Please start it manually.")
            logger.info("💡 Try running: net start MongoDB (as Administrator)")
            return False
    
    # Step 2: Setup database
    if not setup_database():
        logger.error("❌ Database setup failed")
        return False
    
    # Step 3: Start Flask application
    logger.info("🎯 All systems ready!")
    print("=" * 50)
    
    if not start_flask_app():
        logger.error("❌ Failed to start Flask application")
        return False
    
    return True

if __name__ == '__main__':
    try:
        success = main()
        if not success:
            sys.exit(1)
    except Exception as e:
        logger.error(f"❌ Unexpected error: {e}")
        sys.exit(1)
