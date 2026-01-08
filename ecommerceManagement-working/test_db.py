"""
Test script to verify database connection and table creation
"""
def test_db():
    try:
        print("Testing database connection and table creation...")
        
        # Import database components
        from db.db_connection import db
        from dao.user_dao import UserDAO
        from dao.product_dao import ProductDAO
        from dao.category_dao import CategoryDAO
        from dao.order_dao import OrderDAO
        
        # Try to connect to database
        if not db.connect():
            print("✗ Database connection failed")
            print("Note: Make sure MySQL server is running and credentials in config.py are correct")
            print("For XAMPP users, ensure MySQL service is started and credentials are set to:")
            print("  - Username: root")
            print("  - Password: (empty/blank)")
            print("  - Port: 3306 (default)")
            print("You can also use environment variables to configure the database connection")
            return False
        
        print("✓ Database connection successful")
        
        # Create DAO instances
        user_dao = UserDAO()
        product_dao = ProductDAO()
        category_dao = CategoryDAO()
        order_dao = OrderDAO()
        
        print("✓ Database connection successful - DAO instances created")
        
        # Test basic operations to ensure tables exist
        try:
            # Test if tables exist by attempting to fetch data
            users = user_dao.get_all_users()
            products = product_dao.get_all_products()
            categories = category_dao.get_all_categories()
            print("✓ Tables exist and are accessible")
        except Exception as e:
            print(f"✗ Error accessing tables: {e}")
            print("Note: Make sure to create the database and tables first using database_schema.sql")
            return False
        
        # Close database connection
        db.disconnect()
        
        print("\nDatabase test completed successfully!")
        print("Note: Ensure you have created the database and tables using database_schema.sql")
        
    except Exception as e:
        print(f"Database test failed: {e}")
        return False
    
    return True

if __name__ == "__main__":
    test_db()