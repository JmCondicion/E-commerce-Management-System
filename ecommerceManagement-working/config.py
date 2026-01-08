import os

# Database Configuration
DB_CONFIG = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'user': os.getenv('DB_USER', 'root'),
    'password': os.getenv('DB_PASSWORD', ''),  # Empty string 
    'database': os.getenv('DB_NAME', 'ecommerce_db'),
    'charset': 'utf8mb4',
    'port': int(os.getenv('DB_PORT', 3306)) 
}

# Application Configuration
APP_NAME = "E-Commerce Management System"
VERSION = "1.0.0"

# Paths
ASSETS_PATH = os.path.join(os.path.dirname(__file__), 'assets')
IMAGES_PATH = os.path.join(ASSETS_PATH, 'images')