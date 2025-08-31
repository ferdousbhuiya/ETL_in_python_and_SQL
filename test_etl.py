#!/usr/bin/env python3
"""
Simple test script to verify ETL pipeline configuration
"""

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def test_file_paths():
    """Test if all required files exist"""
    print("=== ETL Pipeline File Path Test ===")
    
    # Get data directory
    data_dir = os.getenv('DATA_DIRECTORY', '.')
    print(f"Data Directory: {data_dir}")
    
    # Define file paths
    files_to_check = [
        os.path.join(data_dir, "Chapter_3", "H+ Sport Customers.xlsx"),
        os.path.join(data_dir, "Chapter_4", "H+ Sport products.xlsx"),
        os.path.join(data_dir, "Chapter_4", "H+ Sport orders.xlsx"),
        os.path.join(data_dir, "Chapter_2", "H+ Sport Employees.xlsx")
    ]
    
    print("\nChecking required files:")
    all_files_exist = True
    
    for file_path in files_to_check:
        if os.path.exists(file_path):
            print(f"✅ {file_path}")
        else:
            print(f"❌ {file_path} - NOT FOUND")
            all_files_exist = False
    
    print(f"\nAll files exist: {all_files_exist}")
    return all_files_exist

def test_environment():
    """Test environment variables"""
    print("\n=== Environment Variables Test ===")
    
    required_vars = [
        'DB_SERVER', 'DB_NAME', 'DB_USERNAME', 'DB_PASSWORD',
        'EMAIL_USER', 'EMAIL_PASS', 'EMAIL_TO'
    ]
    
    for var in required_vars:
        value = os.getenv(var)
        if value:
            print(f"✅ {var}: {'*' * len(value)} (configured)")
        else:
            print(f"⚠️  {var}: Not configured (will use defaults)")

def test_etl_import():
    """Test if ETL pipeline can be imported"""
    print("\n=== ETL Pipeline Import Test ===")
    
    try:
        import etl_pipeline
        print("✅ ETL pipeline module imported successfully")
        
        # Test if main function exists
        if hasattr(etl_pipeline, 'update_pipeline'):
            print("✅ update_pipeline function found")
        else:
            print("❌ update_pipeline function not found")
            
    except ImportError as e:
        print(f"❌ Failed to import ETL pipeline: {e}")
    except Exception as e:
        print(f"❌ Error importing ETL pipeline: {e}")

if __name__ == "__main__":
    test_file_paths()
    test_environment()
    test_etl_import()
    
    print("\n=== Test Complete ===")
    print("If all tests pass, you can run: python etl_pipeline.py") 