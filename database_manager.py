#!/usr/bin/env python3
"""
Database Manager for Blood Donation Portal
Handles data export/import between MongoDB and JSON files
"""

import json
import os
import time
from datetime import datetime
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DatabaseManager:
    def __init__(self, mongo_uri='mongodb://localhost:27017/', database_name='blood_portal'):
        self.mongo_uri = mongo_uri
        self.database_name = database_name
        self.db_folder = 'database'
        self.client = None
        self.db = None
        
        # Ensure database folder exists
        os.makedirs(self.db_folder, exist_ok=True)
        
    def connect(self):
        """Connect to MongoDB"""
        try:
            self.client = MongoClient(self.mongo_uri, serverSelectionTimeoutMS=5000)
            self.client.admin.command('ping')
            self.db = self.client[self.database_name]
            logger.info("Successfully connected to MongoDB")
            return True
        except ConnectionFailure as e:
            logger.error(f"Failed to connect to MongoDB: {e}")
            return False
    
    def export_collection_to_json(self, collection_name, filename=None):
        """Export a MongoDB collection to JSON file"""
        if self.db is None:
            logger.error("Not connected to MongoDB")
            return False
        
        try:
            collection = self.db[collection_name]
            documents = list(collection.find())
            
            # Convert ObjectId to string for JSON serialization
            for doc in documents:
                if '_id' in doc:
                    doc['_id'] = str(doc['_id'])
            
            if filename is None:
                filename = f"{collection_name}.json"
            
            filepath = os.path.join(self.db_folder, filename)
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(documents, f, indent=2, ensure_ascii=False)
            
            logger.info(f"Exported {len(documents)} documents from {collection_name} to {filepath}")
            return True
            
        except Exception as e:
            logger.error(f"Error exporting {collection_name}: {e}")
            return False
    
    def import_json_to_collection(self, filename, collection_name=None):
        """Import JSON file to MongoDB collection"""
        if self.db is None:
            logger.error("Not connected to MongoDB")
            return False
        
        try:
            if collection_name is None:
                collection_name = os.path.splitext(filename)[0]
            
            filepath = os.path.join(self.db_folder, filename)
            
            if not os.path.exists(filepath):
                logger.error(f"File {filepath} does not exist")
                return False
            
            with open(filepath, 'r', encoding='utf-8') as f:
                documents = json.load(f)
            
            collection = self.db[collection_name]
            
            # Clear existing data (optional - comment out if you want to keep existing data)
            # collection.delete_many({})
            
            # Insert documents
            if documents:
                result = collection.insert_many(documents)
                logger.info(f"Imported {len(result.inserted_ids)} documents to {collection_name}")
            else:
                logger.info(f"No documents to import from {filename}")
            
            return True
            
        except Exception as e:
            logger.error(f"Error importing {filename}: {e}")
            return False
    
    def export_all_collections(self):
        """Export all collections to JSON files"""
        if self.db is None:
            logger.error("Not connected to MongoDB")
            return False
        
        collections = ['users', 'donors', 'requests']
        success_count = 0
        
        for collection_name in collections:
            if self.export_collection_to_json(collection_name):
                success_count += 1
        
        logger.info(f"Exported {success_count}/{len(collections)} collections successfully")
        return success_count == len(collections)
    
    def import_all_collections(self):
        """Import all JSON files to MongoDB collections"""
        if self.db is None:
            logger.error("Not connected to MongoDB")
            return False
        
        json_files = [f for f in os.listdir(self.db_folder) if f.endswith('.json')]
        success_count = 0
        
        for filename in json_files:
            if self.import_json_to_collection(filename):
                success_count += 1
        
        logger.info(f"Imported {success_count}/{len(json_files)} files successfully")
        return success_count == len(json_files)
    
    def create_backup(self):
        """Create a timestamped backup of all collections"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_folder = os.path.join(self.db_folder, f"backup_{timestamp}")
        os.makedirs(backup_folder, exist_ok=True)
        
        collections = ['users', 'donors', 'requests']
        
        for collection_name in collections:
            try:
                collection = self.db[collection_name]
                documents = list(collection.find())
                
                # Convert ObjectId to string
                for doc in documents:
                    if '_id' in doc:
                        doc['_id'] = str(doc['_id'])
                
                backup_file = os.path.join(backup_folder, f"{collection_name}.json")
                
                with open(backup_file, 'w', encoding='utf-8') as f:
                    json.dump(documents, f, indent=2, ensure_ascii=False)
                
                logger.info(f"Backed up {len(documents)} documents from {collection_name}")
                
            except Exception as e:
                logger.error(f"Error backing up {collection_name}: {e}")
        
        logger.info(f"Backup created in {backup_folder}")
        return backup_folder
    
    def get_collection_stats(self):
        """Get statistics about all collections"""
        if self.db is None:
            return None
        
        stats = {}
        collections = ['users', 'donors', 'requests']
        
        for collection_name in collections:
            try:
                collection = self.db[collection_name]
                count = collection.count_documents({})
                stats[collection_name] = count
            except Exception as e:
                logger.error(f"Error getting stats for {collection_name}: {e}")
                stats[collection_name] = 0
        
        return stats

def main():
    """Main function for command line usage"""
    db_manager = DatabaseManager()
    
    if not db_manager.connect():
        print("❌ Failed to connect to MongoDB")
        return
    
    print("🗄️  Database Manager for Blood Donation Portal")
    print("=" * 50)
    
    while True:
        print("\nChoose an option:")
        print("1. Export all collections to JSON")
        print("2. Import all JSON files to MongoDB")
        print("3. Create backup")
        print("4. Show collection statistics")
        print("5. Export specific collection")
        print("6. Import specific file")
        print("0. Exit")
        
        choice = input("\nEnter your choice (0-6): ").strip()
        
        if choice == '1':
            print("Exporting all collections...")
            if db_manager.export_all_collections():
                print("✅ Export completed successfully!")
            else:
                print("❌ Export failed!")
        
        elif choice == '2':
            print("Importing all JSON files...")
            if db_manager.import_all_collections():
                print("✅ Import completed successfully!")
            else:
                print("❌ Import failed!")
        
        elif choice == '3':
            print("Creating backup...")
            backup_path = db_manager.create_backup()
            print(f"✅ Backup created at: {backup_path}")
        
        elif choice == '4':
            stats = db_manager.get_collection_stats()
            if stats:
                print("\n📊 Collection Statistics:")
                for collection, count in stats.items():
                    print(f"   {collection}: {count} documents")
        
        elif choice == '5':
            collection_name = input("Enter collection name (users/donors/requests): ").strip()
            if collection_name in ['users', 'donors', 'requests']:
                if db_manager.export_collection_to_json(collection_name):
                    print(f"✅ {collection_name} exported successfully!")
                else:
                    print(f"❌ Failed to export {collection_name}")
            else:
                print("❌ Invalid collection name")
        
        elif choice == '6':
            filename = input("Enter JSON filename: ").strip()
            if db_manager.import_json_to_collection(filename):
                print(f"✅ {filename} imported successfully!")
            else:
                print(f"❌ Failed to import {filename}")
        
        elif choice == '0':
            print("👋 Goodbye!")
            break
        
        else:
            print("❌ Invalid choice. Please try again.")

if __name__ == '__main__':
    main()
