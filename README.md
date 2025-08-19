# LangChain AI Agent Framework CLI Tool

A command-line interface for interacting with a LangChain-powered AI agent that includes various tools for enhanced functionality.

## Features

- 🤖 Interactive chat mode with AI agent
- 🔢 Built-in calculator tool for mathematical operations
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
pip install -r requirements.txt
```

3. Set up your OpenAI API key:
   - The tool will prompt you for your API key on first use
   - Or create a `.env` file with: `OPENAI_API_KEY=your_key_here`

## Usage

### Start the CLI tool
```bash
python main.py --help
```

### Interactive Chat Mode
```bash
python main.py chat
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
python main.py create-tool my_new_tool
```

This will generate:
- A new tool template in `tools/my_new_tool.py`
- An example usage file
- Integration instructions for adding it to the agent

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
│   └── calculator_agent.py # Main agent with calculator tool
└── tools/                 # LangChain tools
    ├── __init__.py
    └── calculator.py     # Calculator tool implementation
```

## Available Tools

### Calculator Tool
- Performs mathematical calculations
- Supports basic operations: +, -, *, /, parentheses
- Includes security measures to prevent code injection
- Handles division by zero and invalid expressions

## Creating Custom Tools

1. Generate a new tool template:
```bash
python main.py create-tool weather
```

2. Edit the generated tool file to implement your logic

3. Follow the integration instructions to add it to the agent

## Example Custom Tool Structure

```python
from langchain.tools import BaseTool
from typing import Type
from pydantic import BaseModel, Field

class WeatherInput(BaseModel):
    location: str = Field(description="City or location for weather")

class WeatherTool(BaseTool):
    name = "weather"
    description = "Get weather information for a location"
    args_schema: Type[BaseModel] = WeatherInput

    def _run(self, location: str) -> str:
        # Your tool implementation here
        return f"Weather for {location}: Sunny, 25°C"

def get_weather_tool():
    return WeatherTool()
```

## Contributing

1. Create new tools using the template generator
2. Follow the existing code patterns and security practices
3. Test your tools thoroughly
4. Update documentation as needed

## Security Considerations

- API keys are stored in environment variables
- Calculator tool includes input sanitization
- No code execution outside of safe mathematical expressions