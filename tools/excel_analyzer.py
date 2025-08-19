"""
Excel analysis tool for LangChain agent
Analyzes Excel files, detects columns, and performs basic operations
"""

from langchain_core.tools import tool
import pandas as pd
from pathlib import Path
from typing import Dict, List, Any
import json
import re


class ExcelAnalyzer:
    """Helper class for Excel file analysis."""
    
    def __init__(self, data_folder: str = "data"):
        self.data_folder = Path(data_folder)
        
    def find_header_row(self, df: pd.DataFrame, max_search_rows: int = 10) -> int:
        """
        Find the row that likely contains column headers.
        
        Args:
            df: DataFrame to analyze
            max_search_rows: Maximum number of rows to search for headers
            
        Returns:
            int: Row index of likely header row (0-based)
        """
        best_score = -1
        best_row = 0
        
        for row_idx in range(min(max_search_rows, len(df))):
            row_data = df.iloc[row_idx]
            score = 0
            filled_cells = 0
            
            # Score based on various criteria
            for cell in row_data:
                if pd.isna(cell):
                    continue
                    
                cell_str = str(cell).strip()
                if not cell_str:
                    continue
                
                filled_cells += 1
                
                # Strong preference for text over numbers
                is_number = cell_str.replace('.', '').replace('-', '').replace('+', '').isdigit()
                if not is_number:
                    score += 5
                else:
                    score -= 2  # Penalize numbers
                
                # Prefer meaningful text (contains letters)
                if re.search(r'[a-zA-Z]', cell_str):
                    score += 4
                
                # Prefer common header patterns
                if '_' in cell_str or cell_str.replace('_', ' ').istitle():
                    score += 3
                
                # Look for typical header words
                header_words = ['name', 'id', 'date', 'amount', 'price', 'quantity', 
                              'total', 'sum', 'count', 'avg', 'value', 'score']
                if any(word in cell_str.lower() for word in header_words):
                    score += 2
                
                # Penalize very long strings (likely data, not headers)
                if len(cell_str) > 50:
                    score -= 3
                
                # Penalize dates (likely data)
                if re.match(r'\d{4}-\d{2}-\d{2}|\d{2}/\d{2}/\d{4}', cell_str):
                    score -= 2
            
            # Require at least half the row to be filled for a valid header
            if filled_cells < len(row_data) * 0.3:
                continue
            
            # Normalize by number of filled cells
            if filled_cells > 0:
                score = score / filled_cells
            
            if score > best_score:
                best_score = score
                best_row = row_idx
        
        return best_row
    
    def analyze_columns(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Analyze columns in the DataFrame.
        
        Args:
            df: DataFrame to analyze
            
        Returns:
            Dict with column analysis
        """
        analysis = {
            'column_count': len(df.columns),
            'row_count': len(df),
            'columns': {}
        }
        
        for col in df.columns:
            col_data = df[col].dropna()
            
            # Determine data type
            if col_data.empty:
                data_type = 'empty'
            elif pd.api.types.is_numeric_dtype(col_data):
                data_type = 'numeric'
            elif pd.api.types.is_datetime64_any_dtype(col_data):
                data_type = 'datetime'
            else:
                data_type = 'text'
            
            # Basic statistics
            col_info = {
                'data_type': data_type,
                'non_null_count': len(col_data),
                'null_count': df[col].isna().sum(),
                'unique_count': col_data.nunique()
            }
            
            # Type-specific analysis
            if data_type == 'numeric':
                col_info.update({
                    'min': float(col_data.min()),
                    'max': float(col_data.max()),
                    'mean': float(col_data.mean()),
                    'median': float(col_data.median()),
                    'std': float(col_data.std()) if len(col_data) > 1 else 0
                })
            elif data_type == 'text':
                col_info.update({
                    'most_common': col_data.value_counts().head(3).to_dict(),
                    'avg_length': col_data.astype(str).str.len().mean()
                })
            
            analysis['columns'][col] = col_info
        
        return analysis
    
    def perform_operations(self, df: pd.DataFrame, operations: List[str]) -> Dict[str, Any]:
        """
        Perform basic operations on the DataFrame.
        
        Args:
            df: DataFrame to operate on
            operations: List of operation strings
            
        Returns:
            Dict with operation results
        """
        results = {}
        
        for op in operations:
            try:
                if op.startswith('sum_'):
                    col = op[4:]
                    if col in df.columns and pd.api.types.is_numeric_dtype(df[col]):
                        results[op] = float(df[col].sum())
                
                elif op.startswith('avg_'):
                    col = op[4:]
                    if col in df.columns and pd.api.types.is_numeric_dtype(df[col]):
                        results[op] = float(df[col].mean())
                
                elif op.startswith('min_'):
                    col = op[4:]
                    if col in df.columns and pd.api.types.is_numeric_dtype(df[col]):
                        results[op] = float(df[col].min())
                
                elif op.startswith('max_'):
                    col = op[4:]
                    if col in df.columns and pd.api.types.is_numeric_dtype(df[col]):
                        results[op] = float(df[col].max())
                
                elif op.startswith('count_'):
                    col = op[6:]
                    if col in df.columns:
                        results[op] = int(df[col].notna().sum())
                
                elif op.startswith('unique_'):
                    col = op[7:]
                    if col in df.columns:
                        results[op] = df[col].nunique()
                
                elif op.startswith('top_'):
                    # Find row with maximum value in specified column
                    col = op[4:]
                    if col in df.columns and pd.api.types.is_numeric_dtype(df[col]):
                        max_idx = df[col].idxmax()
                        max_row = df.loc[max_idx]
                        results[op] = {
                            'value': float(max_row[col]),
                            'row_data': max_row.to_dict()
                        }
                
                elif op.startswith('bottom_'):
                    # Find row with minimum value in specified column
                    col = op[7:]
                    if col in df.columns and pd.api.types.is_numeric_dtype(df[col]):
                        min_idx = df[col].idxmin()
                        min_row = df.loc[min_idx]
                        results[op] = {
                            'value': float(min_row[col]),
                            'row_data': min_row.to_dict()
                        }
                
                elif op == 'total_rows':
                    results[op] = len(df)
                
                elif op == 'total_columns':
                    results[op] = len(df.columns)
                
            except Exception as e:
                results[op] = f"Error: {str(e)}"
        
        return results


@tool
def excel_analyzer(query: str) -> str:
    """
    Analyze Excel files in the data folder. Can detect columns even if headers are not in the first row,
    and perform basic operations on the data.
    
    Args:
        query: Analysis request in format: "filename.xlsx [sheet_name] [operations]"
               
               Basic operations:
               - sum_ColumnName - Sum values in column
               - avg_ColumnName - Average of column values  
               - min_ColumnName - Minimum value in column
               - max_ColumnName - Maximum value in column
               - count_ColumnName - Count non-null values
               - unique_ColumnName - Count unique values
               - top_ColumnName - Find row with maximum value (returns full record)
               - bottom_ColumnName - Find row with minimum value (returns full record)
               
               Examples:
               - "employee_data.xlsx" - Basic analysis of columns and data types
               - "employee_data.xlsx top_Salary" - Find employee with highest salary
               - "financial_report.xlsx Revenue sum_Revenue,avg_Revenue" - Analyze Revenue sheet
               - "sales_data.xlsx max_Amount,min_Amount" - Get max/min amounts
               
               For questions like "Who has the largest salary?", use "top_Salary" operation.
               For questions like "Who has the smallest value?", use "bottom_ColumnName" operation.
    
    Returns:
        str: JSON string with analysis results including full row data for top_/bottom_ operations
    """
    try:
        analyzer = ExcelAnalyzer()
        
        # Parse query
        parts = query.strip().split()
        if not parts:
            return "Error: Please specify a filename"
        
        filename = parts[0]
        # Check if second part is an operation or sheet name
        operation_prefixes = ['sum_', 'avg_', 'count_', 'unique_', 'min_', 'max_', 'top_', 'bottom_']
        sheet_name = parts[1] if len(parts) > 1 and not any(parts[1].startswith(prefix) for prefix in operation_prefixes) else None
        
        # Extract operations
        operations = []
        for part in parts[1:]:
            if part != sheet_name and ('_' in part or part in ['total_rows', 'total_columns']):
                operations.extend(part.split(','))
        
        # Check if file exists
        file_path = analyzer.data_folder / filename
        if not file_path.exists():
            available_files = [f.name for f in analyzer.data_folder.glob("*.xlsx")] + \
                            [f.name for f in analyzer.data_folder.glob("*.xls")] + \
                            [f.name for f in analyzer.data_folder.glob("*.csv")]
            return f"Error: File '{filename}' not found. Available files: {available_files}"
        
        # Read Excel file
        if filename.endswith('.csv'):
            df_raw = pd.read_csv(file_path, header=None)
        else:
            if sheet_name:
                df_raw = pd.read_excel(file_path, sheet_name=sheet_name, header=None)
            else:
                df_raw = pd.read_excel(file_path, header=None)
        
        # Find header row
        header_row = analyzer.find_header_row(df_raw)
        
        # Read again with proper headers
        if filename.endswith('.csv'):
            df = pd.read_csv(file_path, skiprows=header_row, nrows=None)
        else:
            if sheet_name:
                df = pd.read_excel(file_path, sheet_name=sheet_name, skiprows=header_row, nrows=None)
            else:
                df = pd.read_excel(file_path, skiprows=header_row, nrows=None)
        
        # If we still don't have good column names, use the header row from raw data
        if header_row > 0:
            try:
                header_names = df_raw.iloc[header_row].fillna('').astype(str).tolist()
                # Clean up header names
                header_names = [name.strip() if name.strip() else f'Column_{i}' 
                              for i, name in enumerate(header_names)]
                if len(header_names) == len(df.columns):
                    df.columns = header_names
            except:
                pass
        
        # Clean column names
        df.columns = [str(col).strip() for col in df.columns]
        
        # Perform analysis
        analysis = analyzer.analyze_columns(df)
        analysis['filename'] = filename
        analysis['sheet_name'] = sheet_name
        analysis['header_row'] = header_row + 1  # Convert to 1-based for user
        
        # Perform requested operations
        if operations:
            analysis['operations'] = analyzer.perform_operations(df, operations)
        
        # Format result for readability
        result = {
            'file_info': {
                'filename': analysis['filename'],
                'sheet_name': analysis.get('sheet_name', 'Default'),
                'header_row': analysis['header_row'],
                'dimensions': f"{analysis['row_count']} rows × {analysis['column_count']} columns"
            },
            'columns': {}
        }
        
        # Simplify column info for output
        for col_name, col_info in analysis['columns'].items():
            result['columns'][col_name] = {
                'type': col_info['data_type'],
                'non_null': col_info['non_null_count'],
                'unique_values': col_info['unique_count']
            }
            
            if col_info['data_type'] == 'numeric':
                result['columns'][col_name].update({
                    'min': col_info['min'],
                    'max': col_info['max'],
                    'mean': round(col_info['mean'], 2)
                })
        
        # Add operations results if any
        if 'operations' in analysis:
            result['operations'] = analysis['operations']
        
        return f"Excel Analysis Results:\n{json.dumps(result, indent=2, default=str)}"
        
    except Exception as e:
        return f"Error analyzing Excel file: {str(e)}"


def get_excel_analyzer_tool():
    """Factory function to create excel analyzer tool instance."""
    return excel_analyzer