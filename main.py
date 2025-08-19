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

if __name__ == "__main__":
    cli()