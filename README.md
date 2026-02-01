# 🚀 Pi-Mono Starter Kit

**Production-ready AI agent toolkit with unified LLM APIs, TUI/web interfaces, and deployment-ready components**

<div align="center">

[![Join The Agentic Advantage](https://img.shields.io/badge/JOIN-The_Agentic_Advantage-blue?style=for-the-badge)](https://www.skool.com/ai-elite-9507/about?ref=67521860944147018da6145e3db6e51c)

*Want to build real projects? Join builders who ship.*

</div>

## 🎯 What You Get

- **Coding Agent CLI** - AI-powered development assistant
- **Unified LLM API** - OpenAI, Anthropic, local models in one interface
- **TUI & Web Libraries** - Ready-to-use interface components
- **Slack Bot Framework** - Enterprise-ready bot deployment
- **vLLM Pod Support** - Local model serving made simple

Inspired by [badlogic/pi-mono](https://github.com/badlogic/pi-mono) but with **actual working code** you can run today.

## ⚡ Quick Start

```bash
# 1. Clone and enter
git clone https://github.com/yourusername/pi-mono-starter
cd pi-mono-starter

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the example
python examples/quickstart.py
```

That's it. You're running AI agents in under 60 seconds.

## 🛠️ Working Examples

### Coding Agent CLI
```python
from src.main import CodingAgent

# Initialize the agent
agent = CodingAgent(model="gpt-4")

# Generate code
result = agent.generate_code(
    prompt="Create a FastAPI endpoint for user authentication",
    language="python"
)

print(result.code)
print(f"Confidence: {result.confidence}")
```

### Unified LLM API
```python
from src.utils import UnifiedLLM

# Works with any provider
llm = UnifiedLLM(provider="openai")  # or "anthropic", "local"

response = llm.chat([
    {"role": "user", "content": "Explain async/await in Python"}
])

print(response.content)
```

### Quick Slack Bot
```python
from src.main import SlackBot

bot = SlackBot(token="your-bot-token")

@bot.command("/code")
def handle_code_request(message):
    agent = CodingAgent()
    return agent.generate_code(message.text)

bot.run()
```

## 📁 Project Structure

```
pi-mono-starter/
├── src/
│   ├── __init__.py      # Package initialization
│   ├── main.py          # Core agent classes (CodingAgent, SlackBot)
│   └── utils.py         # Utilities (UnifiedLLM, TUI helpers)
├── examples/
│   └── quickstart.py    # Working examples to get started
└── requirements.txt     # All dependencies
```

### File Details

- **`src/main.py`** - Main agent implementations. Contains `CodingAgent` for AI-powered coding assistance and `SlackBot` for team integrations.
- **`src/utils.py`** - Utility classes including `UnifiedLLM` for multi-provider LLM access and TUI components.
- **`examples/quickstart.py`** - Complete working examples. Run this first to see everything in action.

## ⚙️ Configuration

Create `.env` file:
```bash
# LLM Providers
OPENAI_API_KEY=your_key_here
ANTHROPIC_API_KEY=your_key_here

# Slack Integration
SLACK_BOT_TOKEN=xoxb-your-token
SLACK_SIGNING_SECRET=your_secret

# vLLM (for local models)
VLLM_ENDPOINT=http://localhost:8000
```

### Provider Setup

**OpenAI:**
```python
llm = UnifiedLLM(provider="openai", model="gpt-4")
```

**Anthropic:**
```python
llm = UnifiedLLM(provider="anthropic", model="claude-3-sonnet")
```

**Local vLLM:**
```python
llm = UnifiedLLM(provider="local", endpoint="http://localhost:8000")
```

## 🚀 Advanced Usage

### Custom Agent Pipeline
```python
from src.main import CodingAgent
from src.utils import UnifiedLLM

# Create custom agent with specific model
custom_llm = UnifiedLLM(provider="anthropic", model="claude-3-opus")
agent = CodingAgent(llm=custom_llm)

# Multi-step code generation
result = agent.generate_code(
    prompt="Build a REST API with authentication",
    include_tests=True,
    include_docs=True
)
```

### TUI Interface
```python
from src.utils import TUIManager

# Create interactive terminal interface
tui = TUIManager()
tui.add_panel("Code Output", result.code)
tui.add_panel("Tests", result.tests)
tui.render()
```

## 🔧 Troubleshooting

### Common Issues

**Import errors:**
```bash
# Make sure you're in the project root
export PYTHONPATH="${PYTHONPATH}:$(pwd)"
```

**API key not found:**
```bash
# Check your .env file exists and has correct keys
cat .env | grep API_KEY
```

**vLLM connection failed:**
```bash
# Test your local endpoint
curl http://localhost:8000/health
```

### Dependencies

If you get dependency conflicts:
```bash
# Create fresh environment
python -m venv venv
source venv/bin/activate  # or `venv\Scripts\activate` on Windows
pip install -r requirements.txt
```

### Model Loading Issues

For local models, ensure sufficient RAM:
- 7B models: 16GB RAM minimum
- 13B models: 32GB RAM minimum
- 70B models: 80GB RAM minimum

## 🤝 Contributing

1. Fork the repo
2. Create feature branch: `git checkout -b feature-name`
3. Add your changes with tests
4. Submit PR with clear description

## 📝 License

MIT License - see LICENSE file for details.

---

<div align="center">

## Ready to Build Something Real?

This starter kit gets you started, but **shipping requires more than code**.

**[The Agentic Advantage](https://www.skool.com/ai-elite-9507/about?ref=67521860944147018da6145e3db6e51c)** is where serious builders:

- Get **weekly implementation guides** (not theory)
- Access **proven templates** that actually work
- Connect with **builders who ship**, not talkers
- Learn the **money-making patterns** others miss

[![Join Now](https://img.shields.io/badge/JOIN-The%20Agentic%20Advantage-green?style=for-the-badge)](https://www.skool.com/ai-elite-9507/about?ref=67521860944147018da6145e3db6e51c)

**Stop collecting tools. Start building.**

</div>