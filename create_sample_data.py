#!/usr/bin/env python3
"""
Script to create sample Excel data for testing the Excel analysis tool
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os

def create_sample_data():
    """Create sample Excel files for testing."""
    
    # Sample 1: Sales data with headers not in first row
    np.random.seed(42)
    dates = [datetime(2024, 1, 1) + timedelta(days=i) for i in range(90)]
    
    sales_data = {
        'Date': dates,
        'Product': np.random.choice(['Laptop', 'Mouse', 'Keyboard', 'Monitor', 'Headphones'], 90),
        'Sales_Amount': np.random.normal(500, 150, 90).round(2),
        'Quantity': np.random.randint(1, 10, 90),
        'Region': np.random.choice(['North', 'South', 'East', 'West'], 90),
        'Salesperson': np.random.choice(['Alice', 'Bob', 'Charlie', 'Diana', 'Eve'], 90)
    }
    
    # Create DataFrame
    df_sales = pd.DataFrame(sales_data)
    
    # Create Excel file with metadata rows at the top
    with pd.ExcelWriter('data/sample_sales_data.xlsx', engine='openpyxl') as writer:
        # Write metadata first
        metadata = pd.DataFrame([
            ['Company Sales Report', '', '', '', '', ''],
            ['Generated on:', datetime.now().strftime('%Y-%m-%d'), '', '', '', ''],
            ['Period:', '2024 Q1', '', '', '', ''],
            ['', '', '', '', '', ''],  # Empty row
        ])
        metadata.to_excel(writer, sheet_name='Sales', index=False, header=False)
        
        # Write actual data starting from row 5 (0-indexed row 4)
        df_sales.to_excel(writer, sheet_name='Sales', startrow=4, index=False)
    
    # Sample 2: Employee data with standard layout
    employee_data = {
        'Employee_ID': [f'EMP{str(i).zfill(3)}' for i in range(1, 51)],
        'Name': [f'Employee_{i}' for i in range(1, 51)],
        'Department': np.random.choice(['IT', 'Sales', 'Marketing', 'HR', 'Finance'], 50),
        'Salary': np.random.normal(60000, 15000, 50).round(0).astype(int),
        'Experience_Years': np.random.randint(1, 15, 50),
        'Performance_Score': np.random.choice(['Excellent', 'Good', 'Average', 'Needs Improvement'], 50)
    }
    
    df_employees = pd.DataFrame(employee_data)
    df_employees.to_excel('data/employee_data.xlsx', index=False)
    
    # Sample 3: Financial data with multiple sheets
    with pd.ExcelWriter('data/financial_report.xlsx', engine='openpyxl') as writer:
        # Revenue sheet
        revenue_data = pd.DataFrame({
            'Month': ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun'],
            'Revenue': [120000, 135000, 128000, 142000, 155000, 148000],
            'Expenses': [80000, 85000, 82000, 88000, 92000, 89000],
            'Profit': [40000, 50000, 46000, 54000, 63000, 59000]
        })
        revenue_data.to_excel(writer, sheet_name='Revenue', index=False)
        
        # Quarterly summary
        quarterly_data = pd.DataFrame({
            'Quarter': ['Q1', 'Q2'],
            'Total_Revenue': [383000, 445000],
            'Total_Expenses': [247000, 269000],
            'Net_Profit': [136000, 176000]
        })
        quarterly_data.to_excel(writer, sheet_name='Quarterly', index=False)
    
    print("✅ Sample Excel files created:")
    print("  - data/sample_sales_data.xlsx (with metadata rows)")
    print("  - data/employee_data.xlsx (standard layout)")
    print("  - data/financial_report.xlsx (multiple sheets)")

if __name__ == "__main__":
    create_sample_data()