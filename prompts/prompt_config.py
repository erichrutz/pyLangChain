"""
Dynamic prompt configuration system for LangChain agents
"""

import os
from pathlib import Path
from typing import Optional


class PromptConfig:
    """Manages dynamic prompt loading and configuration."""
    
    def __init__(self, prompts_dir: str = "prompts"):
        self.prompts_dir = Path(prompts_dir)
        self._system_prompt_cache = None
    
    def load_system_prompt(self, prompt_file: str = "system_prompt.md") -> str:
        """Load system prompt from file with caching."""
        if self._system_prompt_cache is None:
            self._system_prompt_cache = self._read_prompt_file(prompt_file)
        return self._system_prompt_cache
    
    def _read_prompt_file(self, filename: str) -> str:
        """Read prompt content from file."""
        prompt_path = self.prompts_dir / filename
        
        if not prompt_path.exists():
            return self._get_default_prompt()
        
        try:
            with open(prompt_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Extract content after the first markdown header
            lines = content.split('\n')
            content_lines = []
            in_content = False
            
            for line in lines:
                if line.startswith('## Default System Prompt'):
                    in_content = True
                    continue
                elif line.startswith('##') and in_content:
                    break
                elif in_content and line.strip():
                    content_lines.append(line)
            
            if content_lines:
                return '\n'.join(content_lines).strip()
            else:
                # Fallback: return everything after first header
                for i, line in enumerate(lines):
                    if line.startswith('#'):
                        return '\n'.join(lines[i+1:]).strip()
                
        except Exception as e:
            print(f"Warning: Could not read prompt file {prompt_path}: {e}")
            return self._get_default_prompt()
        
        return self._get_default_prompt()
    
    def _get_default_prompt(self) -> str:
        """Fallback default prompt if file loading fails."""
        return """You are a helpful assistant that can perform mathematical calculations using the calculator tool when needed. 

You excel at:
- Understanding user requests and determining when to use tools
- Providing accurate mathematical calculations
- Explaining your reasoning and tool usage
- Handling errors gracefully

Be conversational, helpful, and always explain what you're doing when using tools."""
    
    def reload_prompt(self) -> None:
        """Clear cache and reload prompt from file."""
        self._system_prompt_cache = None
    
    def get_custom_prompt(self, custom_prompt: Optional[str] = None) -> str:
        """Get custom prompt or fall back to system prompt."""
        if custom_prompt:
            return custom_prompt
        return self.load_system_prompt()
    
    def list_available_prompts(self) -> list[str]:
        """List all available prompt files in the prompts directory."""
        if not self.prompts_dir.exists():
            return []
        
        return [
            f.name for f in self.prompts_dir.iterdir() 
            if f.is_file() and f.suffix in ['.md', '.txt']
        ]


# Global instance for easy access
prompt_config = PromptConfig()