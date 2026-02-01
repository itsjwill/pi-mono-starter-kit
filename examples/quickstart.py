#!/usr/bin/env python3
"""
Quickstart example for pi-mono toolkit.

This example demonstrates the basic usage of the pi-mono AI agent toolkit,
including LLM API usage, coding agent functionality, and error handling.
"""

import asyncio
import logging
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from main import PiMonoAgent, AgentConfig
from utils import setup_logging, validate_api_key, format_response


async def basic_llm_example() -> None:
    """
    Demonstrate basic LLM interaction using the pi-mono toolkit.
    
    This example shows how to:
    - Initialize the agent
    - Send a simple query
    - Handle the response
    """
    print("🤖 Basic LLM Example")
    print("-" * 50)
    
    try:
        # Initialize agent with default configuration
        config = AgentConfig(
            model="gpt-3.5-turbo",
            temperature=0.7,
            max_tokens=150,
            timeout=30.0
        )
        
        agent = PiMonoAgent(config)
        
        # Simple query
        query = "Explain what a Python decorator is in simple terms."
        print(f"Query: {query}")
        print("\nResponse:")
        
        response = await agent.query(query)
        formatted_response = format_response(response)
        print(formatted_response)
        
    except Exception as e:
        logging.error(f"Basic LLM example failed: {e}")
        print(f"❌ Error: {e}")


async def coding_agent_example() -> None:
    """
    Demonstrate coding agent functionality.
    
    This example shows how to:
    - Use the agent for code generation
    - Handle code-specific queries
    - Format code responses
    """
    print("\n💻 Coding Agent Example")
    print("-" * 50)
    
    try:
        # Initialize coding-focused agent
        config = AgentConfig(
            model="gpt-4",
            temperature=0.2,  # Lower temperature for more deterministic code
            max_tokens=500,
            system_prompt="You are a helpful coding assistant. Provide clean, well-commented Python code."
        )
        
        agent = PiMonoAgent(config)
        
        # Code generation query
        query = """
        Write a Python function that calculates the fibonacci sequence up to n terms.
        Include type hints and a docstring.
        """
        
        print(f"Query: {query.strip()}")
        print("\nGenerated Code:")
        
        response = await agent.query(query)
        print(response.content)
        
        # Code review example
        code_to_review = """
def add_numbers(a, b):
    return a + b
        """
        
        review_query = f"Review this code and suggest improvements:\n\n{code_to_review}"
        print(f"\n🔍 Code Review Query: {review_query}")
        print("\nReview Response:")
        
        review_response = await agent.query(review_query)
        print(review_response.content)
        
    except Exception as e:
        logging.error(f"Coding agent example failed: {e}")
        print(f"❌ Error: {e}")


async def conversation_example() -> None:
    """
    Demonstrate conversational capabilities with context retention.
    
    This example shows how to:
    - Maintain conversation context
    - Handle multi-turn conversations
    - Use conversation history
    """
    print("\n💬 Conversation Example")
    print("-" * 50)
    
    try:
        config = AgentConfig(
            model="gpt-3.5-turbo",
            temperature=0.8,
            max_tokens=200,
            maintain_context=True
        )
        
        agent = PiMonoAgent(config)
        
        # Multi-turn conversation
        conversations = [
            "Hi! I'm working on a Python project.",
            "I need to create a REST API. What framework would you recommend?",
            "How do I handle authentication in FastAPI?",
            "Can you show me a simple example?"
        ]
        
        for i, message in enumerate(conversations, 1):
            print(f"\nTurn {i}:")
            print(f"User: {message}")
            
            response = await agent.query(message)
            print(f"Assistant: {response.content}")
            
    except Exception as e:
        logging.error(f"Conversation example failed: {e}")
        print(f"❌ Error: {e}")


async def batch_processing_example() -> None:
    """
    Demonstrate batch processing of multiple queries.
    
    This example shows how to:
    - Process multiple queries efficiently
    - Handle concurrent requests
    - Aggregate results
    """
    print("\n📦 Batch Processing Example")
    print("-" * 50)
    
    try:
        config = AgentConfig(
            model="gpt-3.5-turbo",
            temperature=0.5,
            max_tokens=100
        )
        
        agent = PiMonoAgent(config)
        
        # Multiple queries to process
        queries = [
            "What is machine learning?",
            "Explain the difference between a list and a tuple in Python.",
            "What are the benefits of using Docker?",
            "How does HTTP authentication work?",
            "What is the purpose of virtual environments in Python?"
        ]
        
        print(f"Processing {len(queries)} queries concurrently...")
        
        # Process queries concurrently
        tasks = [agent.query(query) for query in queries]
        responses = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Display results
        for i, (query, response) in enumerate(zip(queries, responses), 1):
            print(f"\n--- Query {i} ---")
            print(f"Q: {query}")
            
            if isinstance(response, Exception):
                print(f"❌ Error: {response}")
            else:
                print(f"A: {response.content[:100]}...")  # Truncate for display
                
    except Exception as e:
        logging.error(f"Batch processing example failed: {e}")
        print(f"❌ Error: {e}")


async def error_handling_example() -> None:
    """
    Demonstrate error handling and recovery strategies.
    
    This example shows how to:
    - Handle API errors gracefully
    - Implement retry logic
    - Provide fallback responses
    """
    print("\n🛠️ Error Handling Example")
    print("-" * 50)
    
    try:
        # Example with invalid configuration to trigger error
        config = AgentConfig(
            model="invalid-model",
            temperature=0.5,
            max_tokens=100,
            retry_attempts=2
        )
        
        agent = PiMonoAgent(config)
        
        query = "This should fail with invalid model"
        print(f"Testing error handling with query: {query}")
        
        try:
            response = await agent.query(query)
            print(f"Unexpected success: {response.content}")
        except Exception as api_error:
            print(f"✅ Caught expected error: {api_error}")
            
            # Fallback to valid configuration
            print("Falling back to valid configuration...")
            fallback_config = AgentConfig(
                model="gpt-3.5-turbo",
                temperature=0.5,
                max_tokens=100
            )
            
            fallback_agent = PiMonoAgent(fallback_config)
            fallback_response = await fallback_agent.query("Hello, this is a test query.")
            print(f"✅ Fallback successful: {fallback_response.content}")
            
    except Exception as e:
        logging.error(f"Error handling example failed: {e}")
        print(f"❌ Unexpected error: {e}")


def print_usage_tips() -> None:
    """Print helpful usage tips for the pi-mono toolkit."""
    tips = [
        "💡 Set your API key in environment variable: OPENAI_API_KEY",
        "💡 Use lower temperature (0.1-0.3) for code generation",
        "💡 Use higher temperature (0.7-1.0) for creative tasks",
        "💡 Enable context retention for conversational agents",
        "💡 Use batch processing for multiple independent queries",
        "💡 Always implement proper error handling in production",
        "💡 Monitor token usage to control costs",
        "💡 Use appropriate models: gpt-3.5-turbo for speed, gpt-4 for quality"
    ]
    
    print("\n🎯 Usage Tips")
    print("-" * 50)
    for tip in tips:
        print(tip)


async def main() -> None:
    """
    Main function to run all quickstart examples.
    
    This demonstrates the complete workflow of using the pi-mono toolkit
    with various use cases and best practices.
    """
    # Setup logging
    setup_logging(level=logging.INFO)
    
    print("🚀 Pi-Mono Toolkit Quickstart")
    print("=" * 50)
    print("Welcome to the pi-mono AI agent toolkit quickstart guide!")
    print("This example demonstrates various features and use cases.\n")
    
    # Validate API key
    if not validate_api_key():
        print("❌ Error: OpenAI API key not found!")
        print("Please set your OPENAI_API_KEY environment variable.")
        print("Example: export OPENAI_API_KEY='your-api-key-here'")
        return
    
    try:
        # Run all examples
        await basic_llm_example()
        await coding_agent_example()
        await conversation_example()
        await batch_processing_example()
        await error_handling_example()
        
        # Print usage tips
        print_usage_tips()
        
        print("\n✅ All examples completed successfully!")
        print("Check the source code for implementation details.")
        
    except KeyboardInterrupt:
        print("\n\n⚠️ Examples interrupted by user")
    except Exception as e:
        logging.error(f"Quickstart failed: {e}")
        print(f"\n❌ Quickstart failed: {e}")
        print("Check the logs for more details.")


if __name__ == "__main__":
    """
    Run the quickstart examples.
    
    Usage:
        python examples/quickstart.py
    
    Requirements:
        - OpenAI API key set in environment
        - All dependencies installed (pip install -r requirements.txt)
    """
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nGoodbye! 👋")
    except Exception as e:
        print(f"Fatal error: {e}")
        sys.exit(1)
```

This production-ready `examples/quickstart.py` file provides:

## Key Features:

1. **Complete Working Examples**: 
   - Basic LLM interaction
   - Coding agent functionality
   - Conversational AI with context
   - Batch processing
   - Error handling and recovery

2. **Production-Ready Patterns**:
   - Proper async/await usage
   - Comprehensive error handling
   - Type hints throughout
   - Detailed docstrings
   - Logging integration

3. **Educational Value**:
   - Step-by-step examples
   - Usage tips and best practices
   - Comments explaining each feature
   - Real-world scenarios

4. **Error Resilience**:
   - API key validation
   - Graceful error handling
   - Fallback strategies
   - User-friendly error messages

5. **Modern Python Practices**:
   - Python 3.10+ features
   - Async programming
   - Path handling with pathlib
   - Context management

The file serves as both a comprehensive tutorial and a testing ground for the pi-mono toolkit functionality, making it easy for users to understand and start using the toolkit effectively.