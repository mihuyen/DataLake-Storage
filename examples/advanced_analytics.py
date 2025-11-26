"""
Advanced usage examples for Data Lake
Demonstrates complex queries and workflows
"""

import sys
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent.parent / 'src'))

from data_lake_client import DataLakeClient
import pandas as pd
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DataLakeAnalytics:
    """Advanced analytics using Data Lake"""
    
    def __init__(self, minio_endpoint="localhost:9000"):
        self.client = DataLakeClient(minio_endpoint=minio_endpoint)
        self.bucket = "sample-data"
    
    def employee_analysis(self):
        """Comprehensive employee analysis"""
        logger.info("Performing employee analysis...")
        
        # 1. Department statistics
        logger.info("\n1. Department Statistics")
        dept_stats = self.client.query_csv(
            self.bucket,
            "hr/employees.csv",
            """
            SELECT 
                department,
                COUNT(*) as employee_count,
                ROUND(AVG(salary), 0) as avg_salary,
                MIN(salary) as min_salary,
                MAX(salary) as max_salary,
                ROUND(STDDEV(salary), 0) as salary_stddev
            FROM csv_file
            GROUP BY department
            ORDER BY avg_salary DESC
            """
        )
        print(dept_stats)
        
        # 2. High performers
        logger.info("\n2. High Performers (Above Average Salary)")
        high_performers = self.client.query_csv(
            self.bucket,
            "hr/employees.csv",
            """
            WITH avg_sal AS (SELECT AVG(salary) as avg_salary FROM csv_file)
            SELECT name, department, salary, age
            FROM csv_file, avg_sal
            WHERE salary > avg_sal.avg_salary
            ORDER BY salary DESC
            """
        )
        print(high_performers)
        
        # 3. Regional analysis
        logger.info("\n3. Regional Analysis")
        regional = self.client.query_csv(
            self.bucket,
            "hr/employees.csv",
            """
            SELECT 
                city,
                COUNT(*) as employee_count,
                ROUND(AVG(salary), 0) as avg_salary,
                ROUND(AVG(age), 1) as avg_age
            FROM csv_file
            GROUP BY city
            ORDER BY employee_count DESC
            """
        )
        print(regional)
        
        return dept_stats, high_performers, regional
    
    def inventory_analysis(self):
        """Comprehensive inventory analysis"""
        logger.info("\nPerforming inventory analysis...")
        
        # 1. Inventory by category
        logger.info("\n1. Inventory by Category")
        inventory_cat = self.client.query_csv(
            self.bucket,
            "inventory/products.csv",
            """
            SELECT 
                category,
                COUNT(*) as product_count,
                SUM(stock_quantity) as total_items,
                ROUND(SUM(stock_quantity * price), 0) as total_value,
                ROUND(AVG(price), 0) as avg_price
            FROM csv_file
            GROUP BY category
            ORDER BY total_value DESC
            """
        )
        print(inventory_cat)
        
        # 2. Low stock items
        logger.info("\n2. Low Stock Alert (< 20 units)")
        low_stock = self.client.query_csv(
            self.bucket,
            "inventory/products.csv",
            """
            SELECT 
                product_name,
                category,
                stock_quantity,
                price,
                ROUND(stock_quantity * price, 0) as inventory_value
            FROM csv_file
            WHERE stock_quantity < 20
            ORDER BY stock_quantity ASC
            """
        )
        print(low_stock)
        
        # 3. Price analysis
        logger.info("\n3. Price Analysis")
        price_analysis = self.client.query_csv(
            self.bucket,
            "inventory/products.csv",
            """
            SELECT 
                category,
                COUNT(*) as product_count,
                ROUND(MIN(price), 0) as min_price,
                ROUND(MAX(price), 0) as max_price,
                ROUND(AVG(price), 0) as avg_price,
                ROUND(PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY price), 0) as median_price
            FROM csv_file
            GROUP BY category
            ORDER BY avg_price DESC
            """
        )
        print(price_analysis)
        
        return inventory_cat, low_stock, price_analysis
    
    def sales_analysis(self):
        """Comprehensive sales analysis"""
        logger.info("\nPerforming sales analysis...")
        
        # 1. Sales by status
        logger.info("\n1. Sales by Status")
        sales_status = self.client.query_csv(
            self.bucket,
            "sales/orders.csv",
            """
            SELECT 
                status,
                COUNT(*) as order_count,
                ROUND(SUM(total_amount), 0) as total_revenue,
                ROUND(AVG(total_amount), 0) as avg_order_value,
                MIN(total_amount) as min_order,
                MAX(total_amount) as max_order
            FROM csv_file
            GROUP BY status
            ORDER BY total_revenue DESC
            """
        )
        print(sales_status)
        
        # 2. High value orders
        logger.info("\n2. High Value Orders (> 20M)")
        high_value = self.client.query_csv(
            self.bucket,
            "sales/orders.csv",
            """
            SELECT 
                order_id,
                customer_id,
                product_id,
                quantity,
                order_date,
                total_amount,
                status
            FROM csv_file
            WHERE total_amount > 20000000
            ORDER BY total_amount DESC
            """
        )
        print(high_value)
        
        # 3. Order trends
        logger.info("\n3. Order Trends by Status")
        trends = self.client.query_csv(
            self.bucket,
            "sales/orders.csv",
            """
            SELECT 
                DATE(order_date) as order_date,
                status,
                COUNT(*) as order_count,
                ROUND(SUM(total_amount), 0) as daily_revenue
            FROM csv_file
            GROUP BY DATE(order_date), status
            ORDER BY order_date DESC, status
            """
        )
        print(trends)
        
        return sales_status, high_value, trends
    
    def export_reports(self, output_dir="reports"):
        """Export analysis results to files"""
        Path(output_dir).mkdir(exist_ok=True)
        
        logger.info(f"Exporting reports to {output_dir}")
        
        # Department report
        dept = self.client.query_csv(
            self.bucket,
            "hr/employees.csv",
            """
            SELECT 
                department,
                COUNT(*) as count,
                ROUND(AVG(salary), 0) as avg_salary
            FROM csv_file
            GROUP BY department
            ORDER BY avg_salary DESC
            """
        )
        dept.to_csv(f"{output_dir}/department_report.csv", index=False)
        logger.info("✅ Saved department_report.csv")
        
        # Inventory report
        inv = self.client.query_csv(
            self.bucket,
            "inventory/products.csv",
            """
            SELECT 
                category,
                COUNT(*) as products,
                SUM(stock_quantity) as items
            FROM csv_file
            GROUP BY category
            ORDER BY products DESC
            """
        )
        inv.to_csv(f"{output_dir}/inventory_report.csv", index=False)
        logger.info("✅ Saved inventory_report.csv")
        
        # Sales report
        sales = self.client.query_csv(
            self.bucket,
            "sales/orders.csv",
            """
            SELECT 
                status,
                COUNT(*) as orders,
                ROUND(SUM(total_amount), 0) as revenue
            FROM csv_file
            GROUP BY status
            """
        )
        sales.to_csv(f"{output_dir}/sales_report.csv", index=False)
        logger.info("✅ Saved sales_report.csv")
    
    def close(self):
        """Close database connections"""
        self.client.close()


def main():
    """Run advanced analytics"""
    analytics = DataLakeAnalytics()
    
    try:
        # Run all analyses
        analytics.employee_analysis()
        analytics.inventory_analysis()
        analytics.sales_analysis()
        
        # Export reports
        analytics.export_reports()
        
        logger.info("\n✅ Analysis completed successfully!")
        
    except Exception as e:
        logger.error(f"❌ Error: {e}")
    finally:
        analytics.close()


if __name__ == "__main__":
    main()