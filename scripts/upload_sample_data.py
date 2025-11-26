"""
Script to upload sample CSV data to MinIO Data Lake
"""

import os
import sys
from pathlib import Path

# Add src directory to path
sys.path.append(str(Path(__file__).parent.parent / 'src'))

from data_lake_client import DataLakeClient
import pandas as pd
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def upload_sample_data():
    """Upload sample CSV files to MinIO"""
    
    # Initialize Data Lake client
    client = DataLakeClient(
        minio_endpoint="localhost:9000",
        access_key="minioadmin",
        secret_key="minioadmin123",
        secure=False
    )
    
    # Define data files to upload
    data_dir = Path(__file__).parent.parent / 'data'
    bucket_name = "sample-data"
    
    files_to_upload = [
        ("employees.csv", "hr/employees.csv"),
        ("products.csv", "inventory/products.csv"), 
        ("orders.csv", "sales/orders.csv")
    ]
    
    logger.info(f"Starting upload to bucket: {bucket_name}")
    
    # Create bucket
    client.create_bucket(bucket_name)
    
    # Upload each file
    for local_file, object_name in files_to_upload:
        local_path = data_dir / local_file
        
        if local_path.exists():
            logger.info(f"Uploading {local_file} as {object_name}...")
            success = client.upload_csv(bucket_name, object_name, str(local_path))
            
            if success:
                logger.info(f"✅ Successfully uploaded {local_file}")
                
                # Get table info
                table_info = client.get_table_info(bucket_name, object_name)
                logger.info(f"   - Rows: {table_info['row_count']}")
                logger.info(f"   - Columns: {[col['name'] for col in table_info['columns']]}")
            else:
                logger.error(f"❌ Failed to upload {local_file}")
        else:
            logger.warning(f"⚠️  File not found: {local_path}")
    
    # List all uploaded objects
    logger.info("\nListing all objects in bucket:")
    objects = client.list_objects(bucket_name)
    for obj in objects:
        logger.info(f"  - {obj}")
    
    # Close connection
    client.close()
    logger.info("\n🎉 Upload process completed!")

def demonstrate_queries():
    """Demonstrate various queries on the uploaded data"""
    
    logger.info("=" * 50)
    logger.info("DEMONSTRATING QUERIES")
    logger.info("=" * 50)
    
    # Initialize client
    client = DataLakeClient()
    bucket_name = "sample-data"
    
    # Query 1: Basic employee data
    logger.info("\n1. All employees:")
    result = client.query_csv(bucket_name, "hr/employees.csv", "SELECT * FROM csv_file")
    print(result)
    
    # Query 2: Employees by department
    logger.info("\n2. IT employees only:")
    result = client.query_csv(
        bucket_name, 
        "hr/employees.csv", 
        "SELECT name, age, salary FROM csv_file WHERE department = 'IT'"
    )
    print(result)
    
    # Query 3: Average salary by department
    logger.info("\n3. Average salary by department:")
    result = client.query_csv(
        bucket_name,
        "hr/employees.csv", 
        "SELECT department, AVG(salary) as avg_salary, COUNT(*) as employee_count FROM csv_file GROUP BY department"
    )
    print(result)
    
    # Query 4: Product inventory
    logger.info("\n4. Products with low stock:")
    result = client.query_csv(
        bucket_name,
        "inventory/products.csv",
        "SELECT product_name, category, stock_quantity, price FROM csv_file WHERE stock_quantity < 20"
    )
    print(result)
    
    # Query 5: Order analysis
    logger.info("\n5. Order status summary:")
    result = client.query_csv(
        bucket_name,
        "sales/orders.csv",
        "SELECT status, COUNT(*) as order_count, SUM(total_amount) as total_revenue FROM csv_file GROUP BY status"
    )
    print(result)
    
    # Query 6: Join example (simulated with DuckDB)
    logger.info("\n6. Creating views for complex queries:")
    
    # Create views for easier querying
    client.create_view("employees_view", bucket_name, "hr/employees.csv")
    client.create_view("products_view", bucket_name, "inventory/products.csv") 
    client.create_view("orders_view", bucket_name, "sales/orders.csv")
    
    logger.info("Views created successfully!")
    
    client.close()

if __name__ == "__main__":
    print("MinIO Data Lake - Sample Data Upload")
    print("=" * 40)
    
    try:
        upload_sample_data()
        demonstrate_queries()
    except Exception as e:
        logger.error(f"Error: {e}")
        sys.exit(1)