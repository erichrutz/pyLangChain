"""
Tool template generator for creating new LangChain tools
"""

import os
import click
from pathlib import Path


TOOL_TEMPLATE = '''"""
{tool_name} tool for LangChain agent
"""

from langchain_core.tools import tool


@tool
def {tool_name_lower}(input_param: str) -> str:
    """Description of what this tool does and when to use it.
    
    Args:
        input_param: Description of the input parameter
        
    Returns:
        str: Description of what the tool returns
    """
    try:
        # TODO: Implement your tool logic here
        result = f"Processed: {{input_param}}"
        return result
    
    except Exception as e:
        return f"Error: {{str(e)}}"


def get_{tool_name_lower}_tool():
    """Factory function to create {tool_name_lower} tool instance."""
    return {tool_name_lower}
'''

AGENT_UPDATE_TEMPLATE = '''
# To integrate this tool into your agent, add the following to agents/langchain_agent.py:

# 1. Import the new tool:
from tools.{tool_name_lower} import get_{tool_name_lower}_tool

# 2. Add it to the tools list in the __init__ method:
self.tools = [
    get_calculator_tool(),
    get_{tool_name_lower}_tool(),  # Add this line
]

# Or dynamically add to an existing agent:
from agents.langchain_agent import create_agent
agent = create_agent()
agent.add_tool(get_{tool_name_lower}_tool())
'''


def generate_tool_template(tool_name: str):
    """Generate a new tool template."""
    if not tool_name:
        click.echo("Error: Tool name cannot be empty.")
        return
    
    # Sanitize tool name
    tool_name_clean = tool_name.replace("-", "_").replace(" ", "_")
    tool_name_lower = tool_name_clean.lower()
    
    # Create the tools directory if it doesn't exist
    tools_dir = Path("tools")
    tools_dir.mkdir(exist_ok=True)
    
    # Generate tool file
    tool_file_path = tools_dir / f"{tool_name_lower}.py"
    
    if tool_file_path.exists():
        if not click.confirm(f"Tool '{tool_name}' already exists. Overwrite?"):
            click.echo("Tool generation cancelled.")
            return
    
    # Write the tool file
    tool_content = TOOL_TEMPLATE.format(
        tool_name=tool_name_clean,
        tool_name_lower=tool_name_lower
    )
    
    with open(tool_file_path, 'w') as f:
        f.write(tool_content)
    
    click.echo(f"✅ Tool '{tool_name}' created successfully at {tool_file_path}")
    
    # Show integration instructions
    click.echo("\n📝 Integration Instructions:")
    integration_instructions = AGENT_UPDATE_TEMPLATE.format(tool_name_lower=tool_name_lower)
    click.echo(integration_instructions)
    
    # Create example usage file
    example_file_path = tools_dir / f"{tool_name_lower}_example.py"
    example_content = f'''"""
Example usage of the {tool_name_clean} tool
"""

from tools.{tool_name_lower} import get_{tool_name_lower}_tool

def main():
    """Example of how to use the {tool_name_lower} tool."""
    tool = get_{tool_name_lower}_tool()
    
    # Example usage
    result = tool("example input")
    print(f"Tool result: {{result}}")

if __name__ == "__main__":
    main()
'''
    
    with open(example_file_path, 'w') as f:
        f.write(example_content)
    
    click.echo(f"📄 Example usage file created at {example_file_path}")
    
    click.echo("\n🎉 Tool template generated successfully!")
    click.echo("Next steps:")
    click.echo("1. Edit the tool implementation in the generated file")
    click.echo("2. Update the agent to include your new tool (see instructions above)")
    click.echo("3. Test your tool using the example file")