"""
Pi-Mono Toolkit Main Module

A comprehensive AI agent toolkit providing coding agent CLI, unified LLM API,
TUI & web UI libraries, Slack bot integration, and vLLM pod management.

This module serves as the main entry point for the pi-mono toolkit.
"""

import asyncio
import logging
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Union
import argparse
import json
import os
from dataclasses import dataclass, field
from enum import Enum
import traceback

# Third-party imports
try:
    import aiohttp
    import rich
    from rich.console import Console
    from rich.logging import RichHandler
    from rich.table import Table
    from rich.panel import Panel
    from rich.progress import Progress, SpinnerColumn, TextColumn
except ImportError as e:
    print(f"Missing required dependencies: {e}")
    print("Please run: pip install -r requirements.txt")
    sys.exit(1)

# Local imports
from .utils import (
    load_config,
    validate_config,
    setup_logging,
    APIError,
    ConfigError,
    NetworkError
)


class AgentMode(Enum):
    """Available agent operation modes."""
    CLI = "cli"
    TUI = "tui"
    WEB = "web"
    SLACK = "slack"
    API = "api"


class LLMProvider(Enum):
    """Supported LLM providers."""
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    VLLM = "vllm"
    OLLAMA = "ollama"
    HUGGINGFACE = "huggingface"


@dataclass
class AgentConfig:
    """Configuration for AI agents."""
    name: str
    mode: AgentMode
    provider: LLMProvider
    model: str
    max_tokens: int = 4096
    temperature: float = 0.7
    system_prompt: Optional[str] = None
    tools: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class APIResponse:
    """Standardized API response structure."""
    success: bool
    data: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


class UnifiedLLMAPI:
    """Unified interface for multiple LLM providers."""
    
    def __init__(self, config: Dict[str, Any]):
        """Initialize the unified LLM API.
        
        Args:
            config: Configuration dictionary containing API keys and settings
        """
        self.config = config
        self.session: Optional[aiohttp.ClientSession] = None
        self.console = Console()
        self.logger = logging.getLogger(__name__)
        
    async def __aenter__(self):
        """Async context manager entry."""
        self.session = aiohttp.ClientSession()
        return self
        
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        if self.session:
            await self.session.close()
    
    async def generate(
        self,
        prompt: str,
        provider: LLMProvider,
        model: str,
        **kwargs
    ) -> APIResponse:
        """Generate text using specified LLM provider.
        
        Args:
            prompt: Input prompt for the model
            provider: LLM provider to use
            model: Specific model name
            **kwargs: Additional parameters (temperature, max_tokens, etc.)
            
        Returns:
            APIResponse containing the generated text or error information
        """
        try:
            if provider == LLMProvider.OPENAI:
                return await self._generate_openai(prompt, model, **kwargs)
            elif provider == LLMProvider.ANTHROPIC:
                return await self._generate_anthropic(prompt, model, **kwargs)
            elif provider == LLMProvider.VLLM:
                return await self._generate_vllm(prompt, model, **kwargs)
            elif provider == LLMProvider.OLLAMA:
                return await self._generate_ollama(prompt, model, **kwargs)
            else:
                return APIResponse(
                    success=False,
                    error=f"Unsupported provider: {provider.value}"
                )
        except Exception as e:
            self.logger.error(f"Error generating text: {e}")
            return APIResponse(
                success=False,
                error=str(e),
                metadata={"traceback": traceback.format_exc()}
            )
    
    async def _generate_openai(self, prompt: str, model: str, **kwargs) -> APIResponse:
        """Generate text using OpenAI API."""
        if not self.session:
            raise RuntimeError("Session not initialized")
            
        api_key = self.config.get("openai_api_key")
        if not api_key:
            return APIResponse(success=False, error="OpenAI API key not configured")
        
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": model,
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": kwargs.get("max_tokens", 4096),
            "temperature": kwargs.get("temperature", 0.7)
        }
        
        try:
            async with self.session.post(
                "https://api.openai.com/v1/chat/completions",
                headers=headers,
                json=payload
            ) as response:
                if response.status == 200:
                    data = await response.json()
                    return APIResponse(
                        success=True,
                        data={
                            "text": data["choices"][0]["message"]["content"],
                            "usage": data.get("usage", {}),
                            "model": model
                        }
                    )
                else:
                    error_data = await response.json()
                    return APIResponse(
                        success=False,
                        error=error_data.get("error", {}).get("message", "Unknown error")
                    )
        except aiohttp.ClientError as e:
            return APIResponse(success=False, error=f"Network error: {e}")
    
    async def _generate_anthropic(self, prompt: str, model: str, **kwargs) -> APIResponse:
        """Generate text using Anthropic API."""
        # Implementation for Anthropic Claude API
        return APIResponse(success=False, error="Anthropic integration not yet implemented")
    
    async def _generate_vllm(self, prompt: str, model: str, **kwargs) -> APIResponse:
        """Generate text using vLLM endpoint."""
        vllm_endpoint = self.config.get("vllm_endpoint", "http://localhost:8000")
        
        if not self.session:
            raise RuntimeError("Session not initialized")
        
        payload = {
            "model": model,
            "prompt": prompt,
            "max_tokens": kwargs.get("max_tokens", 4096),
            "temperature": kwargs.get("temperature", 0.7)
        }
        
        try:
            async with self.session.post(
                f"{vllm_endpoint}/v1/completions",
                json=payload
            ) as response:
                if response.status == 200:
                    data = await response.json()
                    return APIResponse(
                        success=True,
                        data={
                            "text": data["choices"][0]["text"],
                            "usage": data.get("usage", {}),
                            "model": model
                        }
                    )
                else:
                    return APIResponse(
                        success=False,
                        error=f"vLLM API error: {response.status}"
                    )
        except aiohttp.ClientError as e:
            return APIResponse(success=False, error=f"vLLM connection error: {e}")
    
    async def _generate_ollama(self, prompt: str, model: str, **kwargs) -> APIResponse:
        """Generate text using Ollama API."""
        ollama_endpoint = self.config.get("ollama_endpoint", "http://localhost:11434")
        
        if not self.session:
            raise RuntimeError("Session not initialized")
        
        payload = {
            "model": model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": kwargs.get("temperature", 0.7),
                "num_predict": kwargs.get("max_tokens", 4096)
            }
        }
        
        try:
            async with self.session.post(
                f"{ollama_endpoint}/api/generate",
                json=payload
            ) as response:
                if response.status == 200:
                    data = await response.json()
                    return APIResponse(
                        success=True,
                        data={
                            "text": data["response"],
                            "model": model,
                            "done": data.get("done", False)
                        }
                    )
                else:
                    return APIResponse(
                        success=False,
                        error=f"Ollama API error: {response.status}"
                    )
        except aiohttp.ClientError as e:
            return APIResponse(success=False, error=f"Ollama connection error: {e}")


class PiMonoAgent:
    """Main AI agent class for the pi-mono toolkit."""
    
    def __init__(self, config: AgentConfig, api_config: Dict[str, Any]):
        """Initialize the Pi-Mono agent.
        
        Args:
            config: Agent configuration
            api_config: API configuration for LLM providers
        """
        self.config = config
        self.api_config = api_config
        self.console = Console()
        self.logger = logging.getLogger(__name__)
        self.llm_api = UnifiedLLMAPI(api_config)
        
    async def run(self, input_data: Union[str, Dict[str, Any]]) -> APIResponse:
        """Run the agent with given input.
        
        Args:
            input_data: Input prompt or structured data
            
        Returns:
            APIResponse with agent output
        """
        try:
            async with self.llm_api:
                if isinstance(input_data, str):
                    prompt = input_data
                else:
                    prompt = input_data.get("prompt", "")
                
                # Add system prompt if configured
                if self.config.system_prompt:
                    prompt = f"{self.config.system_prompt}\n\n{prompt}"
                
                # Generate response using configured LLM
                response = await self.llm_api.generate(
                    prompt=prompt,
                    provider=self.config.provider,
                    model=self.config.model,
                    max_tokens=self.config.max_tokens,
                    temperature=self.config.temperature
                )
                
                return response
                
        except Exception as e:
            self.logger.error(f"Agent run error: {e}")
            return APIResponse(
                success=False,
                error=str(e),
                metadata={"agent": self.config.name}
            )
    
    def display_response(self, response: APIResponse) -> None:
        """Display agent response in a formatted way.
        
        Args:
            response: API response to display
        """
        if response.success and response.data:
            text = response.data.get("text", "")
            panel = Panel(
                text,
                title=f"[bold green]{self.config.name} Response[/bold green]",
                border_style="green"
            )
            self.console.print(panel)
            
            # Display usage info if available
            usage = response.data.get("usage")
            if usage:
                self.console.print(f"[dim]Tokens used: {usage}[/dim]")
        else:
            error_panel = Panel(
                response.error or "Unknown error",
                title="[bold red]Error[/bold red]",
                border_style="red"
            )
            self.console.print(error_panel)


class PiMonoCLI:
    """Command-line interface for the pi-mono toolkit."""
    
    def __init__(self):
        """Initialize the CLI."""
        self.console = Console()
        self.logger = logging.getLogger(__name__)
        
    def create_parser(self) -> argparse.ArgumentParser:
        """Create the argument parser.
        
        Returns:
            Configured argument parser
        """
        parser = argparse.ArgumentParser(
            description="Pi-Mono AI Agent Toolkit",
            formatter_class=argparse.RawDescriptionHelpFormatter,
            epilog="""
Examples:
  python -m src.main chat "Hello, how are you?"
  python -m src.main --provider openai --model gpt-4 generate "Write a Python function"
  python -m src.main --config custom_config.json interactive
            """
        )
        
        parser.add_argument(
            "command",
            choices=["chat", "generate", "interactive", "list-models", "test-connection"],
            help="Command to execute"
        )
        
        parser.add_argument(
            "prompt",
            nargs="?",
            help="Input prompt for the agent"
        )
        
        parser.add_argument(
            "--provider",
            type=str,
            choices=[p.value for p in LLMProvider],
            default="openai",
            help="LLM provider to use"
        )
        
        parser.add_argument(
            "--model",
            type=str,
            default="gpt-3.5-turbo",
            help="Model name to use"
        )
        
        parser.add_argument(
            "--config",
            type=str,
            help="Path to configuration file"
        )
        
        parser.add_argument(
            "--temperature",
            type=float,
            default=0.7,
            help="Temperature for text generation"
        )
        
        parser.add_argument(
            "--max-tokens",
            type=int,
            default=4096,
            help="Maximum tokens to generate"
        )
        
        parser.add_argument(
            "--verbose",
            action="store_true",
            help="Enable verbose logging"
        )
        
        return parser
    
    async def run_command(self, args: argparse.Namespace) -> int:
        """Run the specified command.
        
        Args:
            args: Parsed command line arguments
            
        Returns:
            Exit code (0 for success, 1 for error)
        """
        try:
            # Load configuration
            config_path = args.config or "config.json"
            try:
                api_config = load_config(config_path)
            except (FileNotFoundError, ConfigError):
                # Use environment variables as fallback
                api_config = {
                    "openai_api_key": os.getenv("OPENAI_API_KEY"),
                    "anthropic_api_key": os.getenv("ANTHROPIC_API_KEY"),
                    "vllm_endpoint": os.getenv("VLLM_ENDPOINT", "http://localhost:8000"),
                    "ollama_endpoint": os.getenv("OLLAMA_ENDPOINT", "http://localhost:11434")
                }
            
            # Create agent configuration
            agent_config = AgentConfig(
                name="pi-mono-cli",
                mode=AgentMode.CLI,
                provider=LLMProvider(args.provider),
                model=args.model,
                max_tokens=args.max_tokens,
                temperature=args.temperature
            )
            
            # Create and run agent
            agent = PiMonoAgent(agent_config, api_config)
            
            if args