"""
Data Lake Client for MinIO and DuckDB Integration
Provides functionality to upload CSV files to MinIO and query them using DuckDB
"""

import os
import io
import boto3
import duckdb
import pandas as pd
from typing import List, Dict, Any, Optional
from minio import Minio
from minio.error import S3Error
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DataLakeClient:
    """Client for interacting with MinIO data lake and DuckDB"""
    
    def __init__(self, 
                 minio_endpoint: str = "localhost:9000",
                 access_key: str = "minioadmin", 
                 secret_key: str = "minioadmin123",
                 secure: bool = False):
        """
        Initialize DataLake client
        
        Args:
            minio_endpoint: MinIO server endpoint
            access_key: MinIO access key
            secret_key: MinIO secret key
            secure: Whether to use HTTPS
        """
        self.minio_endpoint = minio_endpoint
        self.access_key = access_key
        self.secret_key = secret_key
        self.secure = secure
        
        # Initialize MinIO client
        self.minio_client = Minio(
            endpoint=self.minio_endpoint,
            access_key=self.access_key,
            secret_key=self.secret_key,
            secure=self.secure
        )
        
        # Initialize DuckDB connection
        self.duckdb_conn = duckdb.connect(':memory:')
        
        # Install and load httpfs extension for S3 access
        self.duckdb_conn.execute("INSTALL httpfs;")
        self.duckdb_conn.execute("LOAD httpfs;")
        
        # Configure S3 settings for DuckDB
        self._configure_duckdb_s3()
        
    def _configure_duckdb_s3(self):
        """Configure DuckDB S3 settings"""
        protocol = "https" if self.secure else "http"
        endpoint_url = f"{protocol}://{self.minio_endpoint}"
        
        self.duckdb_conn.execute(f"""
            SET s3_endpoint='{endpoint_url}';
            SET s3_access_key_id='{self.access_key}';
            SET s3_secret_access_key='{self.secret_key}';
            SET s3_use_ssl={'true' if self.secure else 'false'};
        """)
        
    def create_bucket(self, bucket_name: str) -> bool:
        """
        Create a bucket in MinIO
        
        Args:
            bucket_name: Name of the bucket to create
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            if not self.minio_client.bucket_exists(bucket_name=bucket_name):
                self.minio_client.make_bucket(bucket_name=bucket_name)
                logger.info(f"Bucket '{bucket_name}' created successfully")
                return True
            else:
                logger.info(f"Bucket '{bucket_name}' already exists")
                return True
        except S3Error as e:
            logger.error(f"Error creating bucket '{bucket_name}': {e}")
            return False
    
    def upload_csv(self, bucket_name: str, object_name: str, csv_path: str) -> bool:
        """
        Upload a CSV file to MinIO
        
        Args:
            bucket_name: Name of the bucket
            object_name: Object name in the bucket
            csv_path: Local path to the CSV file
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            # Ensure bucket exists
            self.create_bucket(bucket_name)
            
            # Upload file
            self.minio_client.fput_object(bucket_name=bucket_name, object_name=object_name, file_path=csv_path)
            logger.info(f"File '{csv_path}' uploaded as '{object_name}' to bucket '{bucket_name}'")
            return True
        except S3Error as e:
            logger.error(f"Error uploading file: {e}")
            return False
    
    def upload_dataframe(self, bucket_name: str, object_name: str, df: pd.DataFrame) -> bool:
        """
        Upload a pandas DataFrame as CSV to MinIO
        
        Args:
            bucket_name: Name of the bucket
            object_name: Object name in the bucket
            df: pandas DataFrame to upload
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            # Ensure bucket exists
            self.create_bucket(bucket_name)
            
            # Convert DataFrame to CSV in memory
            csv_buffer = io.StringIO()
            df.to_csv(csv_buffer, index=False)
            csv_data = csv_buffer.getvalue().encode('utf-8')
            
            # Upload to MinIO
            # Upload to MinIO
            self.minio_client.put_object(
                bucket_name=bucket_name, 
                object_name=object_name, 
                data=io.BytesIO(csv_data), 
                length=len(csv_data),
                content_type='text/csv'
            )
            logger.info(f"DataFrame uploaded as '{object_name}' to bucket '{bucket_name}'")
            return True
        except S3Error as e:
            logger.error(f"Error uploading DataFrame: {e}")
            return False
    
    def list_objects(self, bucket_name: str, prefix: str = "") -> List[str]:
        """
        List objects in a bucket
        
        Args:
            bucket_name: Name of the bucket
            prefix: Filter objects by prefix
            
        Returns:
            List[str]: List of object names
        """
        try:
            objects = self.minio_client.list_objects(bucket_name=bucket_name, prefix=prefix, recursive=True)
            return [obj.object_name for obj in objects]
        except S3Error as e:
            logger.error(f"Error listing objects: {e}")
            return []
    
    def query_csv(self, bucket_name: str, object_name: str, query: str) -> pd.DataFrame:
        """
        Query a CSV file in MinIO using DuckDB
        
        Args:
            bucket_name: Name of the bucket
            object_name: Object name in the bucket
            query: SQL query to execute
            
        Returns:
            pd.DataFrame: Query results
        """
        try:
            # Construct S3 URL
            protocol = "https" if self.secure else "http"
            s3_url = f"s3://{bucket_name}/{object_name}"
            
            # Replace table placeholder with S3 URL in query
            if "FROM csv_file" in query:
                query = query.replace("FROM csv_file", f"FROM '{s3_url}'")
            elif "FROM" not in query.upper():
                # If no FROM clause, assume simple SELECT and add FROM
                query = f"{query} FROM '{s3_url}'"
            
            # Execute query
            result = self.duckdb_conn.execute(query).fetchdf()
            logger.info(f"Query executed successfully on {object_name}")
            return result
        except Exception as e:
            logger.error(f"Error executing query: {e}")
            return pd.DataFrame()
    
    def query_multiple_csv(self, bucket_name: str, pattern: str, query: str) -> pd.DataFrame:
        """
        Query multiple CSV files matching a pattern using DuckDB
        
        Args:
            bucket_name: Name of the bucket
            pattern: Pattern to match files (e.g., "*.csv", "data_*.csv")
            query: SQL query to execute
            
        Returns:
            pd.DataFrame: Query results
        """
        try:
            # Construct S3 URL with pattern
            protocol = "https" if self.secure else "http"
            s3_url = f"s3://{bucket_name}/{pattern}"
            
            # Replace table placeholder with S3 URL in query
            if "FROM csv_files" in query:
                query = query.replace("FROM csv_files", f"FROM '{s3_url}'")
            elif "FROM" not in query.upper():
                query = f"{query} FROM '{s3_url}'"
            
            # Execute query
            result = self.duckdb_conn.execute(query).fetchdf()
            logger.info(f"Query executed successfully on pattern {pattern}")
            return result
        except Exception as e:
            logger.error(f"Error executing multi-file query: {e}")
            return pd.DataFrame()
    
    def create_view(self, view_name: str, bucket_name: str, object_name: str):
        """
        Create a DuckDB view for a CSV file in MinIO
        
        Args:
            view_name: Name of the view to create
            bucket_name: Name of the bucket
            object_name: Object name in the bucket
        """
        try:
            protocol = "https" if self.secure else "http"
            s3_url = f"s3://{bucket_name}/{object_name}"
            
            create_view_sql = f"CREATE OR REPLACE VIEW {view_name} AS SELECT * FROM '{s3_url}'"
            self.duckdb_conn.execute(create_view_sql)
            logger.info(f"View '{view_name}' created for {object_name}")
        except Exception as e:
            logger.error(f"Error creating view: {e}")
    
    def get_table_info(self, bucket_name: str, object_name: str) -> Dict[str, Any]:
        """
        Get information about a CSV table structure
        
        Args:
            bucket_name: Name of the bucket
            object_name: Object name in the bucket
            
        Returns:
            Dict[str, Any]: Table information
        """
        try:
            protocol = "https" if self.secure else "http"
            s3_url = f"s3://{bucket_name}/{object_name}"
            
            # Get column information
            describe_result = self.duckdb_conn.execute(f"DESCRIBE SELECT * FROM '{s3_url}'").fetchall()
            
            # Get row count
            count_result = self.duckdb_conn.execute(f"SELECT COUNT(*) FROM '{s3_url}'").fetchone()
            
            return {
                "columns": [{"name": col[0], "type": col[1]} for col in describe_result],
                "row_count": count_result[0] if count_result else 0
            }
        except Exception as e:
            logger.error(f"Error getting table info: {e}")
            return {"columns": [], "row_count": 0}
    
    def close(self):
        """Close DuckDB connection"""
        if self.duckdb_conn:
            self.duckdb_conn.close()


# Example usage functions
def example_usage():
    """Example usage of the DataLakeClient"""
    # Initialize client
    client = DataLakeClient()
    
    # Create sample data
    sample_data = pd.DataFrame({
        'id': [1, 2, 3, 4, 5],
        'name': ['Alice', 'Bob', 'Charlie', 'Diana', 'Eve'],
        'age': [25, 30, 35, 28, 32],
        'city': ['New York', 'London', 'Tokyo', 'Paris', 'Sydney'],
        'salary': [50000, 60000, 70000, 55000, 65000]
    })
    
    # Upload sample data
    bucket_name = "sample-data"
    object_name = "employees.csv"
    
    print("Uploading sample data...")
    success = client.upload_dataframe(bucket_name, object_name, sample_data)
    
    if success:
        print("Sample data uploaded successfully!")
        
        # Query the data
        print("\nQuerying data...")
        
        # Simple select
        result1 = client.query_csv(bucket_name, object_name, "SELECT * FROM csv_file")
        print("All data:")
        print(result1)
        
        # Filtered query
        result2 = client.query_csv(bucket_name, object_name, "SELECT name, age, salary FROM csv_file WHERE age > 30")
        print("\nFiltered data (age > 30):")
        print(result2)
        
        # Aggregation query
        result3 = client.query_csv(bucket_name, object_name, "SELECT city, AVG(salary) as avg_salary FROM csv_file GROUP BY city")
        print("\nAverage salary by city:")
        print(result3)
        
        # Get table info
        print("\nTable information:")
        table_info = client.get_table_info(bucket_name, object_name)
        print(f"Columns: {table_info['columns']}")
        print(f"Row count: {table_info['row_count']}")
    
    # Close connection
    client.close()


if __name__ == "__main__":
    example_usage()