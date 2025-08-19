"""
Interactive chat mode for the LangChain agent
"""

import click
from agents.calculator_agent import create_agent


def start_chat():
    """Start the interactive chat mode."""
    agent = create_agent()
    
    click.echo("🤖 LangChain AI Agent Chat Mode")
    click.echo("Type 'quit', 'exit', or 'bye' to end the conversation.")
    click.echo("Type 'reset' to clear conversation memory.")
    click.echo("Type 'reload' to reload the system prompt from file.")
    click.echo("Type 'help' for available commands.")
    click.echo("-" * 50)
    
    while True:
        try:
            user_input = click.prompt("You", type=str)
            
            # Handle special commands
            if user_input.lower() in ['quit', 'exit', 'bye']:
                click.echo("Goodbye! 👋")
                break
            elif user_input.lower() == 'reset':
                agent.reset_memory()
                click.echo("Memory cleared! 🧹")
                continue
            elif user_input.lower() == 'reload':
                agent.reload_prompt()
                click.echo("Prompt reloaded from file! 🔄")
                continue
            elif user_input.lower() == 'help':
                show_help()
                continue
            
            # Process user input through agent
            with click.progressbar(length=1, label="Thinking") as bar:
                response = agent.chat(user_input)
                bar.update(1)
            
            click.echo(f"Agent: {response}")
            click.echo("-" * 50)
            
        except KeyboardInterrupt:
            click.echo("\nGoodbye! 👋")
            break
        except Exception as e:
            click.echo(f"Error: {str(e)}")


def show_help():
    """Show available commands."""
    help_text = """
Available Commands:
- quit/exit/bye: Exit the chat
- reset: Clear conversation memory
- reload: Reload system prompt from file
- help: Show this help message

Available Tools:
- Calculator: Perform mathematical calculations
  Example: "What is 15 * 23 + 45?"
  Example: "Calculate the area of a circle with radius 5"

Tips:
- Ask mathematical questions and I'll use the calculator tool
- I can remember our conversation context
- Use natural language for calculations
- Edit prompts/system_prompt.md to customize my behavior
    """
    click.echo(help_text)