# LangChain AI Agent Framework CLI Tool

A command-line interface for interacting with a LangChain-powered AI agent that includes various tools for enhanced functionality.

## Features

- 🤖 Interactive chat mode with AI agent
- 🔢 Built-in calculator tool for mathematical operations
- 📊 Excel analysis tool with smart column detection
- 🛠️ Template generator for creating new tools
- 💾 Conversation memory management
- 🔐 Secure OpenAI API key configuration

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd pyLangChain
```

2. Install dependencies:
```bash
pip3 install -r requirements.txt
```

3. Set up your OpenAI API key:
   - The tool will prompt you for your API key on first use
   - Or create a `.env` file with: `OPENAI_API_KEY=your_key_here`

## Usage

### Start the CLI tool
```bash
python3 main.py --help
```

### Interactive Chat Mode
```bash
python3 main.py chat
```

In chat mode, you can:
- Ask questions and get AI-powered responses
- Perform calculations: "What is 15 * 23 + 45?"
- Use natural language for math: "Calculate the area of a circle with radius 5"
- Type `help` for available commands
- Type `reset` to clear conversation memory
- Type `quit`, `exit`, or `bye` to exit

### Create a New Tool
```bash
python3 main.py create-tool my_new_tool
```

This will generate:
- A new tool template in `tools/my_new_tool.py`
- An example usage file
- Integration instructions for adding it to the agent

### Prompt Management
```bash
python3 main.py show-prompt     # Display current system prompt
python3 main.py list-prompts    # List available prompt files
```

In chat mode:
- Type `reload` to reload the prompt from file
- Edit `prompts/system_prompt.md` to customize AI behavior

## Project Structure

```
pyLangChain/
├── main.py                 # Main CLI entry point
├── requirements.txt        # Python dependencies
├── README.md              # This file
├── .env                   # Environment variables (create this)
├── cli/                   # CLI-related modules
│   ├── __init__.py
│   ├── chat.py           # Interactive chat mode
│   ├── config.py         # Configuration management
│   └── tool_generator.py # Tool template generator
├── agents/                # LangChain agents
│   ├── __init__.py
│   └── langchain_agent.py # Generic agent with extensible tools
├── tools/                 # LangChain tools
│   ├── __init__.py
│   ├── calculator.py     # Calculator tool implementation
│   └── excel_analyzer.py # Excel analysis tool
├── prompts/               # Dynamic prompt system
│   ├── __init__.py
│   ├── prompt_config.py  # Prompt management system
│   └── system_prompt.md  # Customizable system prompt
└── data/                  # Excel files for analysis
    ├── README.md         # Data folder documentation
    └── *.xlsx            # Your Excel files
```

## Available Tools

The framework comes with a built-in calculator tool and supports easy addition of custom tools:

### Calculator Tool
- Performs mathematical calculations
- Supports basic operations: +, -, *, /, parentheses
- Includes security measures to prevent code injection
- Handles division by zero and invalid expressions

### Excel Analysis Tool
- Analyzes Excel files (.xlsx, .xls, .csv) in the `data/` folder
- **Smart column detection** - finds headers even if not in first row
- Supports multiple sheets within Excel files
- Basic column operations: sum, average, count, unique values
- Provides data type analysis and statistics
- Security: read-only access, no macro execution

**Usage Examples:**
```
"Analyze the sales data in monthly_report.xlsx"
"Show me the Revenue sheet from financial_report.xlsx with sum of Revenue"
"Calculate average salary from employee_data.xlsx"
```

### Adding Tools to Agent
You can add tools dynamically to any agent:

```python
from agents.langchain_agent import create_agent
from tools.your_tool import get_your_tool

agent = create_agent()
agent.add_tool(get_your_tool())
print(agent.get_tool_names())  # See all loaded tools
```

## Creating Custom Tools

1. Generate a new tool template:
```bash
python3 main.py create-tool weather
```

2. Edit the generated tool file to implement your logic

3. Follow the integration instructions to add it to the agent

## Customizing AI Behavior

### Dynamic Prompt System
The agent's behavior is controlled by a dynamic prompt system that can be customized:

1. **Edit the system prompt**: Modify `prompts/system_prompt.md` to change how the AI behaves
2. **Reload during chat**: Use the `reload` command in chat mode to apply changes
3. **View current prompt**: Use `python3 main.py show-prompt` to see the active prompt

### Prompt Structure
The system prompt defines:
- **Core capabilities** and available tools
- **Interaction style** and personality
- **Tool usage guidelines** and best practices
- **Response format** and communication patterns

Example customizations:
- Change the AI's personality (formal, casual, educational)
- Add domain-specific expertise
- Modify tool usage patterns
- Customize error handling approaches

## Example Custom Tool Structure

```python
from langchain_core.tools import tool

@tool
def weather(location: str) -> str:
    """Get weather information for a location.
    
    Args:
        location: City or location for weather
        
    Returns:
        str: Weather information
    """
    # Your tool implementation here
    return f"Weather for {location}: Sunny, 25°C"

def get_weather_tool():
    return weather
```

## Testing

Run the comprehensive test suite to verify all functionality:

```bash
python3 test_suite.py
```

The test suite covers:
- CLI commands and help system
- Calculator tool functionality and security
- Dynamic prompt system
- Agent creation and management
- Tool generator integration
- Module imports and file structure

## Contributing

1. Create new tools using the template generator
2. Follow the existing code patterns and security practices
3. Run the test suite before committing changes
4. Update documentation as needed

## Security Considerations

- API keys are stored in environment variables
- Calculator tool includes input sanitization
- No code execution outside of safe mathematical expressions