#!/usr/bin/env python3
"""
Setup script for XAMPP environment
This script helps configure the database for XAMPP users
"""
import mysql.connector
from mysql.connector import Error
from config import DB_CONFIG
import os

def create_database():
    """Create the database if it doesn't exist"""
    # Connect to MySQL server without specifying a database
    server_config = DB_CONFIG.copy()
    database_name = server_config.pop('database', 'ecommerce_db')
    
    try:
        # Connect to MySQL server (without specifying database)
        connection = mysql.connector.connect(
            host=server_config['host'],
            port=server_config['port'],
            user=server_config['user'],
            password=server_config['password']
        )
        
        if connection.is_connected():
            cursor = connection.cursor()
            
            # Create database if it doesn't exist
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS {database_name} CHARACTER SET utf8mb4")
            print(f"Database '{database_name}' created or already exists.")
            
            # Use the database
            cursor.execute(f"USE {database_name}")
            
            # Read and execute the schema file
            with open('database_schema.sql', 'r') as schema_file:
                sql_commands = schema_file.read()
                
                # Split by semicolon and execute each command
                for command in sql_commands.split(';'):
                    command = command.strip()
                    if command:
                        try:
                            cursor.execute(command)
                        except Error as e:
                            # Some commands might fail if they already exist, which is OK
                            if "already exists" not in str(e).lower():
                                print(f"Note: {e}")
            
            print("Database tables created successfully!")
            
            # Insert default admin user if users table is empty
            cursor.execute("SELECT COUNT(*) FROM users")
            user_count = cursor.fetchone()[0]
            
            if user_count == 0:
                # Insert default admin user
                cursor.execute("""
                    INSERT INTO users (name, email, password, role) 
                    VALUES (%s, %s, %s, %s)
                """, ("Admin", "admin@example.com", "admin123", "admin"))
                print("Default admin user created: admin@example.com / admin123")
            
            connection.commit()
            cursor.close()
            connection.close()
            print("Database setup completed successfully!")
            return True
            
    except Error as e:
        print(f"Error creating database: {e}")
        print("Make sure XAMPP MySQL service is running.")
        if e.errno == 1045:
            print("Access denied. Check your username and password in config.py")
        elif e.errno == 2003:
            print("Cannot connect to MySQL server. Make sure XAMPP is running.")
        return False

def test_connection():
    """Test the database connection"""
    try:
        from db.db_connection import DatabaseConnection
        db = DatabaseConnection()
        result = db.connect()
        if result:
            print("✓ Database connection successful")
            db.disconnect()
        else:
            print("✗ Database connection failed")
        return result
    except Exception as e:
        print(f"Error testing connection: {e}")
        return False

def main():
    print("E-Commerce Application - XAMPP Setup")
    print("="*40)
    
    print("\n1. Testing database connection...")
    if not test_connection():
        print("\nConnection failed. Please check:")
        print("  - XAMPP Apache and MySQL services are running")
        print("  - MySQL root password is correctly set in config.py")
        print("    (For XAMPP default, password should be empty string)")
        return
    
    print("\n2. Creating database and tables...")
    if create_database():
        print("\nSetup completed successfully!")
        print("\nTo run the application:")
        print("  python main.py")
        print("\nTo run database tests:")
        print("  python test_db.py")
    else:
        print("\nSetup failed. Please check the error messages above.")

if __name__ == "__main__":
    main()