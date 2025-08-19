# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Quick Start Commands

### Development
- **Run the CLI tool**: `python3 main.py --help`
- **Start chat mode**: `python3 main.py chat`
- **Create new tool**: `python3 main.py create-tool <tool_name>`
- **Install dependencies**: `pip3 install -r requirements.txt`
- **Show current prompt**: `python3 main.py show-prompt`
- **List prompt files**: `python3 main.py list-prompts`

### Testing
- **Run full test suite**: `python3 test_suite.py`
- **Test calculator tool**: `python3 -c "from tools.calculator import get_calculator_tool; tool = get_calculator_tool(); print(tool('2+2*3'))"`
- **Test tool generation**: `python3 main.py create-tool test_tool`

## Architecture Overview

This is a **LangChain AI Agent Framework** that provides a CLI interface for interacting with OpenAI's GPT models through specialized tools. The architecture follows a modular plugin pattern:

### Core Components

**Agent System** (`agents/`):
- `LangChainAgent` class uses LangChain's `create_tool_calling_agent` with `AgentExecutor`
- Uses ChatOpenAI with gpt-3.5-turbo model
- Implements tool calling pattern with prompt template for system/human/agent_scratchpad messaging
- Tools are registered in `self.tools` list with dynamic add/remove capabilities

**Tool System** (`tools/`):
- Tools use LangChain's `@tool` decorator (modern approach, not `BaseTool` class)
- Each tool has a factory function `get_<tool_name>_tool()` that returns the decorated function
- Security-first design: calculator tool validates input with regex before `eval()`

**CLI System** (`cli/`):
- Click-based command structure with subcommands
- Interactive chat mode with conversation loop and special commands (help, reset, reload, quit)
- Tool generator creates complete tool templates with integration instructions

**Prompt System** (`prompts/`):
- Dynamic prompt loading from `system_prompt.md`
- Runtime prompt reloading without restart
- Custom prompt support for agent initialization
- Markdown-based prompt configuration with structured sections

### Key Design Patterns

**Tool Integration Pattern**:
1. Create tool function with `@tool` decorator
2. Create factory function that returns the tool
3. Import and add to agent's `self.tools` list
4. Agent automatically discovers and can invoke tools

**Template Generation**:
- `tool_generator.py` creates new tools following the established `@tool` pattern
- Generates both implementation file and example usage file
- Provides specific integration instructions for agent modification

## Important Implementation Details

### LangChain Version Compatibility
- Uses modern LangChain patterns: `create_tool_calling_agent`, `@tool` decorator, `ChatPromptTemplate`
- Agent uses "placeholder" message type for `{agent_scratchpad}` (not "assistant")
- Dependencies use flexible version ranges (`>=`) to avoid conflicts

### Security Considerations
- Calculator tool restricts input to safe mathematical characters: `[0-9+\-*/().\s]`
- API key management through environment variables with `.env` file support
- No arbitrary code execution - only controlled `eval()` for math expressions

### CLI Architecture
- Main entry point delegates to subcommands via Click decorators
- Chat mode implements persistent conversation loop with error handling
- Tool generator follows naming conventions: snake_case filenames, function names

## Configuration Requirements

- **OpenAI API Key**: Set `OPENAI_API_KEY` in `.env` file or environment
- **Python Version**: Compatible with Python 3.9+
- **Dependencies**: LangChain ecosystem (langchain, langchain-openai, langchain-core)

## Adding New Tools

When adding tools, follow this exact pattern:

1. **Use tool generator**: `python3 main.py create-tool <name>`
2. **Implement logic** in the generated `@tool` decorated function
3. **Update agent**: Add import and tool to `agents/langchain_agent.py`:
   ```python
   from tools.new_tool import get_new_tool_tool
   # In __init__:
   self.tools = [get_calculator_tool(), get_new_tool_tool()]
   # Or dynamically: agent.add_tool(get_new_tool_tool())
   ```
4. **Test standalone**: Use the generated example file

The tool generator automatically handles naming conventions and provides integration instructions.