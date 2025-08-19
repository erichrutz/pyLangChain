"""
Calculator tool for LangChain agent
"""

from langchain_core.tools import tool
import re


@tool
def calculator(expression: str) -> str:
    """Useful for performing mathematical calculations. Input should be a valid mathematical expression.
    
    Args:
        expression: Mathematical expression to evaluate
        
    Returns:
        str: The result of the calculation or error message
    """
    try:
        # Security: Only allow basic mathematical operations
        if not re.match(r'^[0-9+\-*/().\s]+$', expression):
            return "Error: Invalid characters in expression. Only numbers and basic operators (+, -, *, /, parentheses) are allowed."
        
        # Replace any spaces and evaluate
        clean_expression = expression.replace(' ', '')
        result = eval(clean_expression)
        return f"Result: {result}"
    
    except ZeroDivisionError:
        return "Error: Division by zero is not allowed."
    except Exception as e:
        return f"Error: Invalid mathematical expression - {str(e)}"


def get_calculator_tool():
    """Factory function to create calculator tool instance."""
    return calculator