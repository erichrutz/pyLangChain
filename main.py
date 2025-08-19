#!/usr/bin/env python3
"""
LangChain AI Agent Framework CLI Tool
"""

import click
import os
from dotenv import load_dotenv
from cli.chat import start_chat
from cli.config import setup_openai_key

load_dotenv()

@click.group()
@click.version_option(version="1.0.0")
def cli():
    """LangChain AI Agent Framework CLI Tool"""
    pass

@cli.command()
def chat():
    """Start interactive chat mode with the AI agent"""
    if not os.getenv("OPENAI_API_KEY"):
        if not setup_openai_key():
            click.echo("OpenAI API key is required to run the chat mode.")
            return
    start_chat()

@cli.command()
@click.argument("tool_name")
def create_tool(tool_name):
    """Create a new tool template"""
    from cli.tool_generator import generate_tool_template
    generate_tool_template(tool_name)

@cli.command()
def show_prompt():
    """Show the current system prompt being used"""
    from prompts.prompt_config import prompt_config
    prompt = prompt_config.load_system_prompt()
    click.echo("Current System Prompt:")
    click.echo("-" * 50)
    click.echo(prompt)

@cli.command()
def list_prompts():
    """List all available prompt files"""
    from prompts.prompt_config import prompt_config
    prompts = prompt_config.list_available_prompts()
    if prompts:
        click.echo("Available prompt files:")
        for prompt_file in prompts:
            click.echo(f"  - {prompt_file}")
    else:
        click.echo("No custom prompt files found in prompts/ directory")

if __name__ == "__main__":
    cli()