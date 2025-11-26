"""
Example queries and use cases for the Data Lake
"""

# Basic Queries
BASIC_QUERIES = {
    "all_employees": """
        SELECT * FROM csv_file
    """,
    
    "employees_by_department": """
        SELECT department, name, salary, age
        FROM csv_file
        WHERE department = 'IT'
        ORDER BY salary DESC
    """,
    
    "high_earners": """
        SELECT name, salary, department
        FROM csv_file
        WHERE salary > 18000000
        ORDER BY salary DESC
    """,
}

# Aggregation Queries
AGGREGATION_QUERIES = {
    "salary_by_department": """
        SELECT 
            department,
            COUNT(*) as employee_count,
            AVG(salary) as avg_salary,
            MIN(salary) as min_salary,
            MAX(salary) as max_salary,
            SUM(salary) as total_salary
        FROM csv_file
        GROUP BY department
        ORDER BY avg_salary DESC
    """,
    
    "city_statistics": """
        SELECT 
            city,
            COUNT(*) as employee_count,
            AVG(age) as avg_age,
            AVG(salary) as avg_salary
        FROM csv_file
        GROUP BY city
        ORDER BY employee_count DESC
    """,
    
    "tenure_analysis": """
        SELECT 
            YEAR(hire_date) as hire_year,
            COUNT(*) as employee_count,
            AVG(salary) as avg_salary
        FROM csv_file
        GROUP BY YEAR(hire_date)
        ORDER BY hire_year DESC
    """,
}

# Window Functions
WINDOW_QUERIES = {
    "salary_ranking": """
        SELECT 
            name,
            department,
            salary,
            ROW_NUMBER() OVER (PARTITION BY department ORDER BY salary DESC) as rank
        FROM csv_file
    """,
    
    "salary_percentile": """
        SELECT 
            name,
            salary,
            PERCENT_RANK() OVER (ORDER BY salary) as percentile
        FROM csv_file
        WHERE PERCENT_RANK() OVER (ORDER BY salary) >= 0.75
    """,
}

# Complex Queries
COMPLEX_QUERIES = {
    "top_earners_per_department": """
        WITH ranked_employees AS (
            SELECT 
                name,
                department,
                salary,
                ROW_NUMBER() OVER (PARTITION BY department ORDER BY salary DESC) as rank
            FROM csv_file
        )
        SELECT name, department, salary
        FROM ranked_employees
        WHERE rank <= 2
    """,
    
    "above_average_salary": """
        WITH avg_salary AS (
            SELECT AVG(salary) as avg_sal FROM csv_file
        )
        SELECT name, salary, department
        FROM csv_file, avg_salary
        WHERE salary > avg_sal
        ORDER BY salary DESC
    """,
}

# Product Inventory Queries
INVENTORY_QUERIES = {
    "low_stock_alert": """
        SELECT 
            product_name, 
            category, 
            stock_quantity, 
            price,
            stock_quantity * price as total_value
        FROM csv_file
        WHERE stock_quantity < 20
        ORDER BY stock_quantity ASC
    """,
    
    "inventory_by_category": """
        SELECT 
            category,
            COUNT(*) as product_count,
            SUM(stock_quantity) as total_items,
            SUM(stock_quantity * price) as total_value,
            AVG(price) as avg_price
        FROM csv_file
        GROUP BY category
        ORDER BY total_value DESC
    """,
    
    "expensive_inventory": """
        SELECT 
            product_name, 
            category,
            price,
            stock_quantity,
            stock_quantity * price as inventory_value
        FROM csv_file
        WHERE price > 10000000
        ORDER BY price DESC
    """,
}

# Sales Analysis Queries
SALES_QUERIES = {
    "order_status_summary": """
        SELECT 
            status,
            COUNT(*) as order_count,
            SUM(total_amount) as total_revenue,
            AVG(total_amount) as avg_order_value,
            MIN(total_amount) as min_order,
            MAX(total_amount) as max_order
        FROM csv_file
        GROUP BY status
        ORDER BY total_revenue DESC
    """,
    
    "high_value_orders": """
        SELECT 
            order_id,
            customer_id,
            order_date,
            total_amount,
            status
        FROM csv_file
        WHERE total_amount > 20000000
        ORDER BY total_amount DESC
    """,
    
    "monthly_sales": """
        SELECT 
            DATE_TRUNC('month', order_date) as month,
            COUNT(*) as order_count,
            SUM(total_amount) as monthly_revenue,
            AVG(total_amount) as avg_order_value
        FROM csv_file
        GROUP BY DATE_TRUNC('month', order_date)
        ORDER BY month DESC
    """,
}

# Usage Example in Python
USAGE_EXAMPLE = """
from src.data_lake_client import DataLakeClient

# Initialize
client = DataLakeClient()

# Example 1: Basic Query
result = client.query_csv(
    "sample-data",
    "hr/employees.csv",
    '''SELECT name, salary, department FROM csv_file WHERE salary > 20000000'''
)
print(result)

# Example 2: Aggregation
result = client.query_csv(
    "sample-data",
    "inventory/products.csv",
    INVENTORY_QUERIES['inventory_by_category']
)
print(result)

# Example 3: Save to local file
df = client.query_csv(
    "sample-data",
    "sales/orders.csv",
    SALES_QUERIES['order_status_summary']
)
df.to_csv('reports/sales_summary.csv', index=False)

client.close()
"""

if __name__ == "__main__":
    print("Data Lake Example Queries")
    print("=" * 50)
    print("\nBasic Queries:")
    for name, query in BASIC_QUERIES.items():
        print(f"\n{name}:")
        print(query)
    
    print("\n\nAggregation Queries:")
    for name, query in AGGREGATION_QUERIES.items():
        print(f"\n{name}:")
        print(query)