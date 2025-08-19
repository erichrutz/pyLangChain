"""
weather tool for LangChain agent
"""

from langchain_core.tools import tool


@tool
def weather(input_param: str) -> str:
    """Description of what this tool does and when to use it.
    
    Args:
        input_param: Description of the input parameter
        
    Returns:
        str: Description of what the tool returns
    """
    try:
        # TODO: Implement your tool logic here
        result = f"Processed: {input_param}"
        return result
    
    except Exception as e:
        return f"Error: {str(e)}"


def get_weather_tool():
    """Factory function to create weather tool instance."""
    return weather
