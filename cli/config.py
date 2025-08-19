"""
Configuration management for the CLI tool
"""

import os
import click
from dotenv import set_key


def setup_openai_key() -> bool:
    """Setup OpenAI API key interactively."""
    api_key = click.prompt(
        "Please enter your OpenAI API key",
        type=str,
        hide_input=True
    )
    
    if api_key:
        # Save to .env file
        env_file = ".env"
        set_key(env_file, "OPENAI_API_KEY", api_key)
        os.environ["OPENAI_API_KEY"] = api_key
        click.echo("OpenAI API key saved successfully!")
        return True
    
    return False


def get_openai_key() -> str:
    """Get OpenAI API key from environment."""
    return os.getenv("OPENAI_API_KEY", "")