"""
Utility functions for the pi-mono toolkit.

This module provides common utilities for logging, configuration management,
file operations, API helpers, and other shared functionality.
"""

import asyncio
import functools
import json
import logging
import os
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, TypeVar, Union
import yaml
import aiofiles
import httpx
from rich.console import Console
from rich.logging import RichHandler
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.table import Table


# Type variables
T = TypeVar('T')
F = TypeVar('F', bound=Callable[..., Any])

# Global console instance
console = Console()


class ConfigManager:
    """Configuration manager for loading and managing app settings."""
    
    def __init__(self, config_path: Optional[Union[str, Path]] = None):
        """Initialize configuration manager.
        
        Args:
            config_path: Path to configuration file. Defaults to 'config.yaml'
        """
        self.config_path = Path(config_path) if config_path else Path("config.yaml")
        self._config: Dict[str, Any] = {}
        self._load_config()
    
    def _load_config(self) -> None:
        """Load configuration from file."""
        if self.config_path.exists():
            try:
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    if self.config_path.suffix.lower() in ['.yaml', '.yml']:
                        self._config = yaml.safe_load(f) or {}
                    elif self.config_path.suffix.lower() == '.json':
                        self._config = json.load(f)
                    else:
                        console.print(f"[yellow]Warning: Unsupported config format: {self.config_path}[/yellow]")
            except Exception as e:
                console.print(f"[red]Error loading config: {e}[/red]")
        
        # Load environment variables
        self._load_env_vars()
    
    def _load_env_vars(self) -> None:
        """Load environment variables with PI_MONO_ prefix."""
        for key, value in os.environ.items():
            if key.startswith('PI_MONO_'):
                config_key = key[8:].lower().replace('_', '.')
                self._set_nested_value(config_key, value)
    
    def _set_nested_value(self, key: str, value: Any) -> None:
        """Set nested configuration value using dot notation."""
        keys = key.split('.')
        current = self._config
        
        for k in keys[:-1]:
            if k not in current:
                current[k] = {}
            current = current[k]
        
        current[keys[-1]] = value
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value using dot notation.
        
        Args:
            key: Configuration key (supports dot notation)
            default: Default value if key not found
            
        Returns:
            Configuration value or default
        """
        keys = key.split('.')
        current = self._config
        
        try:
            for k in keys:
                current = current[k]
            return current
        except (KeyError, TypeError):
            return default
    
    def set(self, key: str, value: Any) -> None:
        """Set configuration value using dot notation.
        
        Args:
            key: Configuration key (supports dot notation)
            value: Value to set
        """
        self._set_nested_value(key, value)
    
    def save(self) -> None:
        """Save current configuration to file."""
        try:
            self.config_path.parent.mkdir(parents=True, exist_ok=True)
            with open(self.config_path, 'w', encoding='utf-8') as f:
                if self.config_path.suffix.lower() in ['.yaml', '.yml']:
                    yaml.dump(self._config, f, default_flow_style=False)
                elif self.config_path.suffix.lower() == '.json':
                    json.dump(self._config, f, indent=2)
        except Exception as e:
            console.print(f"[red]Error saving config: {e}[/red]")


def setup_logging(
    level: str = "INFO",
    log_file: Optional[str] = None,
    rich_logging: bool = True
) -> logging.Logger:
    """Set up logging configuration.
    
    Args:
        level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_file: Optional log file path
        rich_logging: Whether to use rich formatting
        
    Returns:
        Configured logger instance
    """
    logger = logging.getLogger("pi-mono")
    logger.setLevel(getattr(logging, level.upper()))
    
    # Clear existing handlers
    logger.handlers.clear()
    
    # Console handler
    if rich_logging:
        console_handler = RichHandler(console=console, show_path=False)
    else:
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setFormatter(
            logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        )
    
    logger.addHandler(console_handler)
    
    # File handler
    if log_file:
        file_handler = logging.FileHandler(log_file)
        file_handler.setFormatter(
            logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        )
        logger.addHandler(file_handler)
    
    return logger


def retry(
    max_attempts: int = 3,
    delay: float = 1.0,
    backoff: float = 2.0,
    exceptions: tuple = (Exception,)
) -> Callable[[F], F]:
    """Retry decorator for functions.
    
    Args:
        max_attempts: Maximum number of retry attempts
        delay: Initial delay between retries in seconds
        backoff: Multiplier for delay after each attempt
        exceptions: Tuple of exceptions to catch and retry on
        
    Returns:
        Decorated function
    """
    def decorator(func: F) -> F:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            current_delay = delay
            last_exception = None
            
            for attempt in range(max_attempts):
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    last_exception = e
                    if attempt == max_attempts - 1:
                        break
                    
                    console.print(f"[yellow]Attempt {attempt + 1} failed: {e}. Retrying in {current_delay}s...[/yellow]")
                    time.sleep(current_delay)
                    current_delay *= backoff
            
            raise last_exception
        return wrapper
    return decorator


async def async_retry(
    max_attempts: int = 3,
    delay: float = 1.0,
    backoff: float = 2.0,
    exceptions: tuple = (Exception,)
) -> Callable[[F], F]:
    """Async retry decorator for async functions.
    
    Args:
        max_attempts: Maximum number of retry attempts
        delay: Initial delay between retries in seconds
        backoff: Multiplier for delay after each attempt
        exceptions: Tuple of exceptions to catch and retry on
        
    Returns:
        Decorated async function
    """
    def decorator(func: F) -> F:
        @functools.wraps(func)
        async def wrapper(*args, **kwargs):
            current_delay = delay
            last_exception = None
            
            for attempt in range(max_attempts):
                try:
                    return await func(*args, **kwargs)
                except exceptions as e:
                    last_exception = e
                    if attempt == max_attempts - 1:
                        break
                    
                    console.print(f"[yellow]Attempt {attempt + 1} failed: {e}. Retrying in {current_delay}s...[/yellow]")
                    await asyncio.sleep(current_delay)
                    current_delay *= backoff
            
            raise last_exception
        return wrapper
    return decorator


class APIClient:
    """Generic HTTP API client with common functionality."""
    
    def __init__(
        self,
        base_url: str,
        timeout: float = 30.0,
        headers: Optional[Dict[str, str]] = None
    ):
        """Initialize API client.
        
        Args:
            base_url: Base URL for API requests
            timeout: Request timeout in seconds
            headers: Default headers for requests
        """
        self.base_url = base_url.rstrip('/')
        self.timeout = timeout
        self.default_headers = headers or {}
        self._client: Optional[httpx.AsyncClient] = None
    
    async def __aenter__(self):
        """Async context manager entry."""
        self._client = httpx.AsyncClient(
            base_url=self.base_url,
            timeout=self.timeout,
            headers=self.default_headers
        )
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        if self._client:
            await self._client.aclose()
    
    @async_retry(max_attempts=3, delay=1.0, exceptions=(httpx.RequestError, httpx.TimeoutException))
    async def request(
        self,
        method: str,
        endpoint: str,
        **kwargs
    ) -> httpx.Response:
        """Make HTTP request.
        
        Args:
            method: HTTP method
            endpoint: API endpoint
            **kwargs: Additional arguments for httpx request
            
        Returns:
            HTTP response
            
        Raises:
            httpx.HTTPError: For HTTP errors
        """
        if not self._client:
            raise RuntimeError("APIClient must be used as async context manager")
        
        url = f"{self.base_url}/{endpoint.lstrip('/')}"
        response = await self._client.request(method, url, **kwargs)
        response.raise_for_status()
        return response
    
    async def get(self, endpoint: str, **kwargs) -> httpx.Response:
        """Make GET request."""
        return await self.request("GET", endpoint, **kwargs)
    
    async def post(self, endpoint: str, **kwargs) -> httpx.Response:
        """Make POST request."""
        return await self.request("POST", endpoint, **kwargs)
    
    async def put(self, endpoint: str, **kwargs) -> httpx.Response:
        """Make PUT request."""
        return await self.request("PUT", endpoint, **kwargs)
    
    async def delete(self, endpoint: str, **kwargs) -> httpx.Response:
        """Make DELETE request."""
        return await self.request("DELETE", endpoint, **kwargs)


async def read_file_async(file_path: Union[str, Path]) -> str:
    """Read file contents asynchronously.
    
    Args:
        file_path: Path to file
        
    Returns:
        File contents as string
        
    Raises:
        FileNotFoundError: If file doesn't exist
        IOError: For file reading errors
    """
    async with aiofiles.open(file_path, 'r', encoding='utf-8') as f:
        return await f.read()


async def write_file_async(file_path: Union[str, Path], content: str) -> None:
    """Write content to file asynchronously.
    
    Args:
        file_path: Path to file
        content: Content to write
        
    Raises:
        IOError: For file writing errors
    """
    path = Path(file_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    
    async with aiofiles.open(path, 'w', encoding='utf-8') as f:
        await f.write(content)


def format_bytes(bytes_count: int) -> str:
    """Format bytes into human readable format.
    
    Args:
        bytes_count: Number of bytes
        
    Returns:
        Formatted string (e.g., "1.5 MB")
    """
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if bytes_count < 1024.0:
            return f"{bytes_count:.1f} {unit}"
        bytes_count /= 1024.0
    return f"{bytes_count:.1f} PB"


def format_duration(seconds: float) -> str:
    """Format duration in seconds to human readable format.
    
    Args:
        seconds: Duration in seconds
        
    Returns:
        Formatted string (e.g., "1h 30m 45s")
    """
    if seconds < 60:
        return f"{seconds:.1f}s"
    elif seconds < 3600:
        minutes = int(seconds // 60)
        secs = seconds % 60
        return f"{minutes}m {secs:.1f}s"
    else:
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = seconds % 60
        return f"{hours}h {minutes}m {secs:.1f}s"


def create_progress_bar(description: str = "Processing") -> Progress:
    """Create a rich progress bar.
    
    Args:
        description: Description for the progress bar
        
    Returns:
        Progress instance
    """
    return Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
        transient=True
    )


def print_table(data: List[Dict[str, Any]], title: Optional[str] = None) -> None:
    """Print data as a formatted table.
    
    Args:
        data: List of dictionaries to display
        title: Optional table title
    """
    if not data:
        console.print("[yellow]No data to display[/yellow]")
        return
    
    table = Table(title=title, show_header=True, header_style="bold magenta")
    
    # Add columns based on first row keys
    for key in data[0].keys():
        table.add_column(str(key).title())
    
    # Add rows
    for row in data:
        table.add_row(*[str(value) for value in row.values()])
    
    console.print(table)


def validate_url(url: str) -> bool:
    """Validate if string is a valid URL.
    
    Args:
        url: URL string to validate
        
    Returns:
        True if valid URL, False otherwise
    """
    try:
        import urllib.parse
        result = urllib.parse.urlparse(url)
        return all([result.scheme, result.netloc])
    except Exception:
        return False


def get_timestamp() -> str:
    """Get current timestamp as ISO format string.
    
    Returns:
        ISO format timestamp string
    """
    return datetime.now().isoformat()


def safe_json_loads(json_str: str, default: Any = None) -> Any:
    """Safely parse JSON string.
    
    Args:
        json_str: JSON string to parse
        default: Default value if parsing fails
        
    Returns:
        Parsed JSON or default value
    """
    try:
        return json.loads(json_str)
    except (json.JSONDecodeError, TypeError):
        return default


def safe_json_dumps(obj: Any, default: Any = None) -> str:
    """Safely serialize object to JSON string.
    
    Args:
        obj: Object to serialize
        default: Default value if serialization fails
        
    Returns:
        JSON string or default value as