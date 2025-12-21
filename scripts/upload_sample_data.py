"""
Script to upload sample CSV data to MinIO Data Lake
"""

import os
import sys
from pathlib import Path
import time

# Add src directory to path
sys.path.append(str(Path(__file__).parent.parent / 'src'))

try:
    from data_lake_client import DataLakeClient
except ImportError:
    # If run in an environment where src is not in path yet
    sys.path.append(str(Path.cwd() / 'src'))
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
    try:
        client.create_bucket(bucket_name)
    except Exception as e:
        logger.error(f"Failed to create bucket: {e}")
        return

    # Check/Create data dir if not exists (for demo purpose if files are missing)
    if not data_dir.exists():
        logger.warning(f"Data directory {data_dir} not found. Creating dummy data...")
        data_dir.mkdir(parents=True, exist_ok=True)
        # Create dummy CSVs
        pd.DataFrame({'id': [1,2], 'name': ['A','B'], 'department':['IT','HR'], 'salary':[1000,2000]}).to_csv(data_dir / "employees.csv", index=False)
        pd.DataFrame({'id': [1,2], 'product_name': ['P1','P2'], 'category':['C1','C2'], 'stock_quantity':[10,5], 'price':[100,200]}).to_csv(data_dir / "products.csv", index=False)
        pd.DataFrame({'id': [1,2], 'status': ['Pending','Completed'], 'total_amount':[500,600]}).to_csv(data_dir / "orders.csv", index=False)
    
    # Upload each file
    for local_file, object_name in files_to_upload:
        local_path = data_dir / local_file
        
        if local_path.exists():
            logger.info(f"Uploading {local_file} as {object_name}...")
            # Retry logic
            max_retries = 3
            for i in range(max_retries):
                try:
                    success = client.upload_csv(bucket_name, object_name, str(local_path))
                    if success:
                        logger.info(f"✅ Successfully uploaded {local_file}")
                        # Get table info
                        try:
                            table_info = client.get_table_info(bucket_name, object_name)
                            # logger.info(f"   - Rows: {table_info['row_count']}")
                        except Exception as e:
                            logger.warning(f"Could not get table info immediately: {e}")
                        break
                    else:
                        logger.warning(f"Upload returned False for {local_file}")
                except Exception as e:
                    logger.error(f"Attempt {i+1} failed: {e}")
                    time.sleep(1)
        else:
            logger.warning(f"⚠️  File not found: {local_path}")
    
    # List all uploaded objects
    logger.info("\nListing all objects in bucket:")
    try:
        objects = client.list_objects(bucket_name)
        for obj in objects:
            logger.info(f"  - {obj}")
    except Exception as e:
        logger.error(f"Failed to list objects: {e}")
    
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
    
    queries = [
        ("1. All employees", "hr/employees.csv", "SELECT * FROM csv_file"),
        ("2. IT employees only", "hr/employees.csv", "SELECT name, salary FROM csv_file WHERE department = 'IT'"),
        ("3. Avg salary by dept", "hr/employees.csv", "SELECT department, AVG(salary) as avg_salary FROM csv_file GROUP BY department"),
        ("4. Low stock products", "inventory/products.csv", "SELECT product_name, stock_quantity FROM csv_file WHERE stock_quantity < 20")
    ]

    for title, file_path, query in queries:
        logger.info(f"\n{title}:")
        try:
            result = client.query_csv(bucket_name, file_path, query)
            print(result)
        except Exception as e:
             logger.error(f"Query failed: {e}")

    client.close()

if __name__ == "__main__":
    print("MinIO Data Lake - Sample Data Upload")
    print("=" * 40)
    
    try:
        upload_sample_data()
        demonstrate_queries()
    except Exception as e:
        logger.error(f"Critical Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
