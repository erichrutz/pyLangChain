"""
Example usage of the weather tool
"""

from tools.weather import get_weather_tool

def main():
    """Example of how to use the weather tool."""
    tool = get_weather_tool()
    
    # Example usage
    result = tool("example input")
    print(f"Tool result: {result}")

if __name__ == "__main__":
    main()
