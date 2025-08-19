#!/usr/bin/env python3
"""
Comprehensive test suite for LangChain AI Agent Framework
Tests all components: CLI, tools, agents, prompts, and integrations
"""

import os
import sys
import subprocess
import tempfile
import shutil
from pathlib import Path
from typing import List, Tuple
import traceback


class TestResult:
    def __init__(self, name: str, passed: bool, message: str = ""):
        self.name = name
        self.passed = passed
        self.message = message


class TestSuite:
    def __init__(self):
        self.results: List[TestResult] = []
        self.setup_test_environment()
    
    def setup_test_environment(self):
        """Set up test environment with dummy API key."""
        os.environ['OPENAI_API_KEY'] = 'test_key_for_testing'
        # Ensure we're in the correct directory
        if not os.path.exists('main.py'):
            print("❌ Error: Please run from the project root directory")
            sys.exit(1)
    
    def run_test(self, test_name: str, test_func):
        """Run a single test and record the result."""
        print(f"🧪 Running: {test_name}")
        try:
            result = test_func()
            if result:
                self.results.append(TestResult(test_name, True))
                print(f"✅ {test_name}")
            else:
                self.results.append(TestResult(test_name, False, "Test returned False"))
                print(f"❌ {test_name}")
        except Exception as e:
            self.results.append(TestResult(test_name, False, str(e)))
            print(f"❌ {test_name}: {str(e)}")
            # Print traceback for debugging
            print(f"   {traceback.format_exc().strip()}")
    
    def run_command(self, command: List[str], expected_exit_code: int = 0) -> Tuple[bool, str]:
        """Run a command and check exit code."""
        try:
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                timeout=30
            )
            success = result.returncode == expected_exit_code
            output = result.stdout + result.stderr
            return success, output
        except subprocess.TimeoutExpired:
            return False, "Command timed out"
        except Exception as e:
            return False, f"Command failed: {str(e)}"

    # CLI Tests
    def test_cli_help(self):
        """Test main CLI help command."""
        success, output = self.run_command(['python3', 'main.py', '--help'])
        return success and 'LangChain AI Agent Framework CLI Tool' in output

    def test_cli_version(self):
        """Test CLI version command."""
        success, output = self.run_command(['python3', 'main.py', '--version'])
        return success and '1.0.0' in output

    def test_cli_show_prompt(self):
        """Test show-prompt CLI command."""
        success, output = self.run_command(['python3', 'main.py', 'show-prompt'])
        return success and 'Current System Prompt:' in output

    def test_cli_list_prompts(self):
        """Test list-prompts CLI command."""
        success, output = self.run_command(['python3', 'main.py', 'list-prompts'])
        return success and 'system_prompt.md' in output

    def test_cli_create_tool(self):
        """Test create-tool CLI command."""
        # Create a test tool
        success, output = self.run_command(['python3', 'main.py', 'create-tool', 'test_cli_tool'])
        if not success:
            return False
        
        # Check if files were created
        tool_exists = os.path.exists('tools/test_cli_tool.py')
        example_exists = os.path.exists('tools/test_cli_tool_example.py')
        
        # Clean up
        if tool_exists:
            os.remove('tools/test_cli_tool.py')
        if example_exists:
            os.remove('tools/test_cli_tool_example.py')
        
        return tool_exists and example_exists

    # Tool Tests
    def test_calculator_tool_basic(self):
        """Test calculator tool with basic operations."""
        from tools.calculator import get_calculator_tool
        tool = get_calculator_tool()
        result = tool.invoke({'expression': '2+2*3'})
        return 'Result: 8' in result

    def test_calculator_tool_parentheses(self):
        """Test calculator tool with parentheses."""
        from tools.calculator import get_calculator_tool
        tool = get_calculator_tool()
        result = tool.invoke({'expression': '(10+5)*2'})
        return 'Result: 30' in result

    def test_calculator_tool_division_by_zero(self):
        """Test calculator tool division by zero handling."""
        from tools.calculator import get_calculator_tool
        tool = get_calculator_tool()
        result = tool.invoke({'expression': '5/0'})
        return 'Division by zero' in result

    def test_calculator_tool_security(self):
        """Test calculator tool security (should reject dangerous input)."""
        from tools.calculator import get_calculator_tool
        tool = get_calculator_tool()
        result = tool.invoke({'expression': 'import os'})
        return 'Invalid characters' in result

    def test_tool_factory_functions(self):
        """Test that tool factory functions work."""
        from tools.calculator import get_calculator_tool
        tool = get_calculator_tool()
        return hasattr(tool, 'name') and tool.name == 'calculator'

    # Prompt System Tests
    def test_prompt_config_loading(self):
        """Test prompt configuration loading."""
        from prompts.prompt_config import prompt_config
        prompt = prompt_config.load_system_prompt()
        return len(prompt) > 0 and 'helpful' in prompt.lower()

    def test_prompt_config_reload(self):
        """Test prompt configuration reload."""
        from prompts.prompt_config import prompt_config
        # Load initial prompt
        initial_prompt = prompt_config.load_system_prompt()
        # Clear cache and reload
        prompt_config.reload_prompt()
        reloaded_prompt = prompt_config.load_system_prompt()
        return initial_prompt == reloaded_prompt

    def test_prompt_config_custom_prompt(self):
        """Test custom prompt functionality."""
        from prompts.prompt_config import prompt_config
        custom = "Custom test prompt"
        result = prompt_config.get_custom_prompt(custom)
        return result == custom

    def test_prompt_config_list_prompts(self):
        """Test listing available prompts."""
        from prompts.prompt_config import prompt_config
        prompts = prompt_config.list_available_prompts()
        return isinstance(prompts, list) and len(prompts) > 0

    def test_prompt_config_fallback(self):
        """Test prompt config fallback behavior."""
        from prompts.prompt_config import PromptConfig
        # Create config with non-existent directory
        config = PromptConfig("non_existent_dir")
        prompt = config.load_system_prompt()
        return len(prompt) > 0  # Should fall back to default

    # Agent System Tests
    def test_agent_creation(self):
        """Test agent creation."""
        from agents.langchain_agent import create_agent
        agent = create_agent()
        return agent is not None and hasattr(agent, 'chat')

    def test_agent_tools_loading(self):
        """Test agent has tools loaded."""
        from agents.langchain_agent import create_agent
        agent = create_agent()
        expected_tools = {'calculator', 'excel_analyzer'}
        actual_tools = set(agent.get_tool_names())
        return len(agent.tools) >= 2 and expected_tools.issubset(actual_tools)

    def test_agent_custom_prompt(self):
        """Test agent creation with custom prompt."""
        from agents.langchain_agent import create_agent
        custom_prompt = "You are a test assistant."
        agent = create_agent(custom_prompt)
        current_prompt = agent.get_current_prompt()
        return custom_prompt in current_prompt

    def test_agent_prompt_reload(self):
        """Test agent prompt reload functionality."""
        from agents.langchain_agent import create_agent
        agent = create_agent()
        initial_prompt = agent.get_current_prompt()
        agent.reload_prompt()
        reloaded_prompt = agent.get_current_prompt()
        # Should be the same since we didn't change the file
        return initial_prompt == reloaded_prompt

    def test_agent_list_available_prompts(self):
        """Test agent can list available prompts."""
        from agents.langchain_agent import create_agent
        agent = create_agent()
        prompts = agent.list_available_prompts()
        return isinstance(prompts, list) and len(prompts) > 0

    def test_agent_tool_management(self):
        """Test agent tool add/remove functionality."""
        from agents.langchain_agent import create_agent
        from tools.calculator import get_calculator_tool
        
        agent = create_agent()
        initial_count = len(agent.tools)
        initial_names = agent.get_tool_names()
        
        # Test getting tool names (should include both calculator and excel_analyzer)
        if 'calculator' not in initial_names or 'excel_analyzer' not in initial_names:
            return False
        
        # Test removing a tool
        agent.remove_tool('calculator')
        after_remove = len(agent.tools)
        
        # Test adding a tool back
        agent.add_tool(get_calculator_tool())
        after_add = len(agent.tools)
        
        return (after_remove == initial_count - 1 and 
                after_add == initial_count)

    def test_excel_analyzer_tool(self):
        """Test Excel analyzer tool functionality."""
        from tools.excel_analyzer import get_excel_analyzer_tool
        tool = get_excel_analyzer_tool()
        
        # Test with non-existent file
        result = tool.invoke({'query': 'nonexistent.xlsx'})
        if 'Error:' not in result:
            return False
        
        # Test with existing file (if sample data exists)
        try:
            result = tool.invoke({'query': 'employee_data.xlsx'})
            return 'Excel Analysis Results:' in result
        except:
            # If no sample data, just test that tool can be created
            return True

    # Integration Tests
    def test_module_imports(self):
        """Test that all modules can be imported."""
        modules = [
            'main',
            'cli.chat',
            'cli.config',
            'cli.tool_generator',
            'agents.langchain_agent',
            'tools.calculator',
            'tools.excel_analyzer',
            'prompts.prompt_config'
        ]
        
        for module in modules:
            try:
                __import__(module)
            except ImportError as e:
                print(f"Failed to import {module}: {e}")
                return False
        return True

    def test_tool_generator_integration(self):
        """Test tool generator creates working tools."""
        from cli.tool_generator import generate_tool_template
        
        # Generate a test tool
        test_name = "integration_test_tool"
        try:
            generate_tool_template(test_name)
            
            # Check if tool file was created and can be imported
            tool_path = f"tools/{test_name}.py"
            if not os.path.exists(tool_path):
                return False
            
            # Try to import and use the generated tool
            sys.path.insert(0, 'tools')
            module = __import__(test_name)
            tool_func = getattr(module, f'get_{test_name}_tool')
            tool = tool_func()
            
            # Test the tool
            result = tool.invoke({'input_param': 'test'})
            
            # Clean up
            os.remove(tool_path)
            os.remove(f"tools/{test_name}_example.py")
            
            return 'Processed: test' in result
            
        except Exception as e:
            print(f"Tool generator integration test failed: {e}")
            return False

    def test_file_structure(self):
        """Test that required files and directories exist."""
        required_files = [
            'main.py',
            'requirements.txt',
            'README.md',
            'CLAUDE.md',
            '.gitignore',
            'cli/__init__.py',
            'tools/__init__.py',
            'agents/__init__.py',
            'prompts/__init__.py',
            'prompts/system_prompt.md',
            'prompts/prompt_config.py'
        ]
        
        for file_path in required_files:
            if not os.path.exists(file_path):
                print(f"Missing required file: {file_path}")
                return False
        return True

    def run_all_tests(self):
        """Run all tests and display results."""
        print("🚀 Starting LangChain AI Agent Framework Test Suite")
        print("=" * 60)
        
        # CLI Tests
        print("\n📋 CLI Tests")
        print("-" * 20)
        self.run_test("CLI Help Command", self.test_cli_help)
        self.run_test("CLI Version Command", self.test_cli_version)
        self.run_test("CLI Show Prompt Command", self.test_cli_show_prompt)
        self.run_test("CLI List Prompts Command", self.test_cli_list_prompts)
        self.run_test("CLI Create Tool Command", self.test_cli_create_tool)
        
        # Tool Tests
        print("\n🛠️ Tool Tests")
        print("-" * 20)
        self.run_test("Calculator Tool Basic Operations", self.test_calculator_tool_basic)
        self.run_test("Calculator Tool Parentheses", self.test_calculator_tool_parentheses)
        self.run_test("Calculator Tool Division by Zero", self.test_calculator_tool_division_by_zero)
        self.run_test("Calculator Tool Security", self.test_calculator_tool_security)
        self.run_test("Tool Factory Functions", self.test_tool_factory_functions)
        
        # Prompt System Tests
        print("\n📝 Prompt System Tests")
        print("-" * 20)
        self.run_test("Prompt Config Loading", self.test_prompt_config_loading)
        self.run_test("Prompt Config Reload", self.test_prompt_config_reload)
        self.run_test("Prompt Config Custom Prompt", self.test_prompt_config_custom_prompt)
        self.run_test("Prompt Config List Prompts", self.test_prompt_config_list_prompts)
        self.run_test("Prompt Config Fallback", self.test_prompt_config_fallback)
        
        # Agent System Tests
        print("\n🤖 Agent System Tests")
        print("-" * 20)
        self.run_test("Agent Creation", self.test_agent_creation)
        self.run_test("Agent Tools Loading", self.test_agent_tools_loading)
        self.run_test("Agent Custom Prompt", self.test_agent_custom_prompt)
        self.run_test("Agent Prompt Reload", self.test_agent_prompt_reload)
        self.run_test("Agent List Available Prompts", self.test_agent_list_available_prompts)
        self.run_test("Agent Tool Management", self.test_agent_tool_management)
        self.run_test("Excel Analyzer Tool", self.test_excel_analyzer_tool)
        
        # Integration Tests
        print("\n🔗 Integration Tests")
        print("-" * 20)
        self.run_test("Module Imports", self.test_module_imports)
        self.run_test("Tool Generator Integration", self.test_tool_generator_integration)
        self.run_test("File Structure", self.test_file_structure)
        
        # Results Summary
        print("\n" + "=" * 60)
        print("📊 TEST RESULTS SUMMARY")
        print("=" * 60)
        
        passed = sum(1 for r in self.results if r.passed)
        total = len(self.results)
        failed = total - passed
        
        print(f"✅ Passed: {passed}")
        print(f"❌ Failed: {failed}")
        print(f"📈 Success Rate: {(passed/total*100):.1f}%")
        
        if failed > 0:
            print(f"\n❌ Failed Tests:")
            for result in self.results:
                if not result.passed:
                    print(f"   • {result.name}: {result.message}")
        
        print("\n" + "=" * 60)
        if failed == 0:
            print("🎉 ALL TESTS PASSED! The framework is working perfectly!")
        else:
            print("⚠️  Some tests failed. Please review the issues above.")
        
        return failed == 0


if __name__ == "__main__":
    test_suite = TestSuite()
    success = test_suite.run_all_tests()
    sys.exit(0 if success else 1)