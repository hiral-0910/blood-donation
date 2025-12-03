#!/usr/bin/env python3
"""
Test script for MongoDB connection and CRUD operations
"""

import requests
import json
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure

def test_mongodb_connection():
    """Test direct MongoDB connection"""
    print("Testing MongoDB connection...")
    try:
        client = MongoClient('mongodb://localhost:27017/', serverSelectionTimeoutMS=5000)
        client.admin.command('ping')
        db = client['blood_portal']
        
        # Test collections
        users_count = db['users'].count_documents({})
        donors_count = db['donors'].count_documents({})
        requests_count = db['requests'].count_documents({})
        
        print(f"✅ MongoDB connection successful!")
        print(f"   Users: {users_count}")
        print(f"   Donors: {donors_count}")
        print(f"   Requests: {requests_count}")
        
        return True
    except ConnectionFailure as e:
        print(f"❌ MongoDB connection failed: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

def test_flask_health_endpoint():
    """Test Flask application health endpoint"""
    print("\nTesting Flask health endpoint...")
    try:
        response = requests.get('http://localhost:5000/health', timeout=10)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Flask application is healthy!")
            print(f"   Status: {data['status']}")
            print(f"   Database: {data['database']}")
            print(f"   Collections: {data['collections']}")
            return True
        else:
            print(f"❌ Health check failed with status: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("❌ Flask application is not running on localhost:5000")
        return False
    except Exception as e:
        print(f"❌ Error testing Flask endpoint: {e}")
        return False

def test_crud_operations():
    """Test basic CRUD operations"""
    print("\nTesting CRUD operations...")
    try:
        client = MongoClient('mongodb://localhost:27017/')
        db = client['blood_portal']
        test_collection = db['test_collection']
        
        # Create
        test_doc = {'name': 'Test User', 'email': 'test@example.com'}
        result = test_collection.insert_one(test_doc)
        doc_id = result.inserted_id
        print(f"✅ Create operation successful: {doc_id}")
        
        # Read
        found_doc = test_collection.find_one({'_id': doc_id})
        if found_doc:
            print(f"✅ Read operation successful: {found_doc['name']}")
        else:
            print("❌ Read operation failed")
            return False
        
        # Update
        test_collection.update_one({'_id': doc_id}, {'$set': {'name': 'Updated User'}})
        updated_doc = test_collection.find_one({'_id': doc_id})
        if updated_doc and updated_doc['name'] == 'Updated User':
            print("✅ Update operation successful")
        else:
            print("❌ Update operation failed")
            return False
        
        # Delete
        delete_result = test_collection.delete_one({'_id': doc_id})
        if delete_result.deleted_count == 1:
            print("✅ Delete operation successful")
        else:
            print("❌ Delete operation failed")
            return False
        
        return True
    except Exception as e:
        print(f"❌ CRUD operations failed: {e}")
        return False

def main():
    """Run all tests"""
    print("🧪 Blood Donation Portal - Connection Tests")
    print("=" * 50)
    
    tests = [
        test_mongodb_connection,
        test_flask_health_endpoint,
        test_crud_operations
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
        print()
    
    print("=" * 50)
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Your MongoDB and Flask setup is working correctly.")
    else:
        print("⚠️  Some tests failed. Please check your setup.")
    
    return passed == total

if __name__ == '__main__':
    main()
