import mysql.connector
from mysql.connector import Error
from config import DB_CONFIG


class DatabaseConnection:
    def __init__(self):
        self.connection = None
        self.cursor = None

    def connect(self):
        """Create a database connection"""
        try:
            # First try to connect with the specified database
            self.connection = mysql.connector.connect(**DB_CONFIG)
            if self.connection.is_connected():
                self.cursor = self.connection.cursor()
                print("Successfully connected to MySQL database")
                return True
        except Error as e:
            print(f"Error connecting to MySQL database: {e}")
            
            # Handle common XAMPP-specific errors
            if e.errno == 1045:  # Access denied error
                print("Access denied. Check your username and password.")
                print("For XAMPP users: Try setting password to empty string in config.py")
            elif e.errno == 2003:  # Can't connect to MySQL server
                print("Cannot connect to MySQL server. Make sure XAMPP MySQL service is running.")
            elif e.errno == 1049:  # Unknown database error
                print("Database does not exist. Please create the database first.")
                print("Run the SQL script in database_schema.sql to create the database and tables.")
            else:
                print(f"MySQL Error Code: {e.errno}")
                print("Make sure XAMPP is running and MySQL service is started.")
            return False

    def disconnect(self):
        """Close the database connection"""
        if self.connection and self.connection.is_connected():
            self.cursor.close()
            self.connection.close()
            print("MySQL connection closed")

    def execute_query(self, query, params=None):
        """Execute a query that doesn't return data (INSERT, UPDATE, DELETE) with auto-commit"""
        try:
            if params:
                self.cursor.execute(query, params)
            else:
                self.cursor.execute(query)
            self.connection.commit()
            return True
        except Error as e:
            print(f"Error executing query: {e}")
            self.connection.rollback()
            return False

    def execute_query_without_commit(self, query, params=None):
        """Execute a query that doesn't return data (INSERT, UPDATE, DELETE) without auto-commit for transactions"""
        try:
            if params:
                self.cursor.execute(query, params)
            else:
                self.cursor.execute(query)
            return True
        except Error as e:
            print(f"Error executing query: {e}")
            # Don't rollback here, let the calling function handle transaction
            return False

    def fetch_all(self, query, params=None):
        """Execute a SELECT query and return all results"""
        try:
            if params:
                self.cursor.execute(query, params)
            else:
                self.cursor.execute(query)
            return self.cursor.fetchall()
        except Error as e:
            print(f"Error fetching data: {e}")
            return []

    def fetch_one(self, query, params=None):
        """Execute a SELECT query and return one result"""
        try:
            if params:
                self.cursor.execute(query, params)
            else:
                self.cursor.execute(query)
            return self.cursor.fetchone()
        except Error as e:
            print(f"Error fetching data: {e}")
            return None


# Global database instance
db = DatabaseConnection()