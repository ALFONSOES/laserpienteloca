#!/usr/bin/env python3
"""
Database management script for LaserPienteLoca 2.0
"""

import os
import sys
from datetime import datetime

# Add the web_app directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'web_app'))

from app import app, db, User

def init_database():
    """Initialize the database"""
    with app.app_context():
        print("Creating database tables...")
        db.create_all()
        print("Database tables created successfully!")
        
        # Check if database file exists
        basedir = os.path.abspath(os.path.dirname(__file__))
        db_path = os.path.join(basedir, 'web_app', 'laserpienteloca.db')
        if os.path.exists(db_path):
            print(f"Database file created at: {db_path}")
        else:
            print("Warning: Database file not found!")

def check_database():
    """Check database status"""
    with app.app_context():
        print("Checking database status...")
        
        # Count users
        user_count = User.query.count()
        print(f"Total users in database: {user_count}")
        
        # List all users
        if user_count > 0:
            users = User.query.all()
            print("\nUsers in database:")
            for user in users:
                print(f"  ID: {user.id}, Name: {user.name}, Email: {user.email}, Provider: {user.provider}")
                print(f"    High Score: {user.high_score}, Games Played: {user.games_played}")
        else:
            print("No users found in database.")

def create_test_user():
    """Create a test user"""
    with app.app_context():
        test_user = User(
            email="test@example.com",
            name="Test User",
            provider="test",
            provider_id="test123",
            high_score=100,
            games_played=5,
            total_time_played=300
        )
        
        db.session.add(test_user)
        db.session.commit()
        print("Test user created successfully!")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        if sys.argv[1] == "init":
            init_database()
        elif sys.argv[1] == "check":
            check_database()
        elif sys.argv[1] == "test":
            create_test_user()
        else:
            print("Usage: python db_manager.py [init|check|test]")
    else:
        print("Database Manager for LaserPienteLoca 2.0")
        print("Usage: python db_manager.py [init|check|test]")
        print("  init  - Initialize database")
        print("  check - Check database status")
        print("  test  - Create test user")
