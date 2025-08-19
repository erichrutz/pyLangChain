"""
Generic LangChain agent with extensible tool integration
"""

from langchain.agents import create_tool_calling_agent, AgentExecutor
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from tools.calculator import get_calculator_tool
from tools.excel_analyzer import get_excel_analyzer_tool
from prompts.prompt_config import prompt_config
import os


class LangChainAgent:
    def __init__(self, custom_prompt: str = None):
        self.llm = ChatOpenAI(
            model="gpt-3.5-turbo",
            temperature=0,
            api_key=os.getenv("OPENAI_API_KEY")
        )
        
        # Initialize tools (can be extended with additional tools)
        self.tools = [get_calculator_tool(), get_excel_analyzer_tool()]
        
        # Load system prompt from file or use custom prompt
        system_prompt = prompt_config.get_custom_prompt(custom_prompt)
        
        # Create prompt template
        self.prompt = ChatPromptTemplate.from_messages([
            ("system", system_prompt),
            ("human", "{input}"),
            ("placeholder", "{agent_scratchpad}")
        ])
        
        # Create agent
        agent = create_tool_calling_agent(self.llm, self.tools, self.prompt)
        
        # Create agent executor
        self.agent_executor = AgentExecutor(
            agent=agent,
            tools=self.tools,
            verbose=True,
            handle_parsing_errors=True,
            max_iterations=3
        )
    
    def chat(self, message: str) -> str:
        """Process a message through the agent."""
        try:
            response = self.agent_executor.invoke({"input": message})
            return response["output"]
        except Exception as e:
            return f"Sorry, I encountered an error: {str(e)}"
    
    def reset_memory(self):
        """Reset the conversation memory (not implemented in this version)."""
        pass
    
    def reload_prompt(self):
        """Reload the system prompt from file and reinitialize agent."""
        # Clear prompt cache
        prompt_config.reload_prompt()
        
        # Load updated prompt
        system_prompt = prompt_config.load_system_prompt()
        
        # Create new prompt template
        self.prompt = ChatPromptTemplate.from_messages([
            ("system", system_prompt),
            ("human", "{input}"),
            ("placeholder", "{agent_scratchpad}")
        ])
        
        # Recreate agent with new prompt
        agent = create_tool_calling_agent(self.llm, self.tools, self.prompt)
        
        # Update agent executor
        self.agent_executor = AgentExecutor(
            agent=agent,
            tools=self.tools,
            verbose=True,
            handle_parsing_errors=True,
            max_iterations=3
        )
    
    def get_current_prompt(self) -> str:
        """Get the current system prompt being used."""
        return self.prompt.messages[0].prompt.template
    
    def list_available_prompts(self) -> list[str]:
        """List all available prompt files."""
        return prompt_config.list_available_prompts()
    
    def _reinitialize_agent(self):
        """Reinitialize the agent with current tools and prompt."""
        agent = create_tool_calling_agent(self.llm, self.tools, self.prompt)
        self.agent_executor = AgentExecutor(
            agent=agent,
            tools=self.tools,
            verbose=True,
            handle_parsing_errors=True,
            max_iterations=3
        )
    
    def add_tool(self, tool):
        """Add a tool to the agent's toolkit."""
        self.tools.append(tool)
        self._reinitialize_agent()
    
    def remove_tool(self, tool_name: str):
        """Remove a tool from the agent's toolkit by name."""
        self.tools = [tool for tool in self.tools if tool.name != tool_name]
        self._reinitialize_agent()
    
    def get_tool_names(self) -> list[str]:
        """Get list of all tool names currently loaded."""
        return [tool.name for tool in self.tools]


def create_agent(custom_prompt: str = None):
    """Factory function to create agent instance."""
    return LangChainAgent(custom_prompt)

def add_tool_to_agent(agent: LangChainAgent, tool):
    """Add a tool to an existing agent and reinitialize."""
    agent.tools.append(tool)
    agent._reinitialize_agent()  # Reinitialize with new tools
    return agent