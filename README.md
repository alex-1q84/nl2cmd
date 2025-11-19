# nl2cmd - Natural Language to Command Line Tool

A lightweight tool that converts natural language descriptions into shell commands using OpenAI API.

## Features

- **Minimal Dependencies**: Only relies on `openai` and `httpx`, maximizing use of Python built-in packages
- **Modern Toolchain**: Uses `uv` + `venv` for Python environment management, `ruff` for code quality
- **Safe & Reliable**: Multi-layer security checks to prevent dangerous command execution
- **Seamless Integration**: Perfect integration with Kitty terminal, supports hotkey operation
- **Smart Context**: Automatically detects current directory, Git status, and other environment info
- **Command History**: Records execution history for learning and improvement

## Quick Start

### 1. Requirements

- Python 3.8+
- [uv](https://github.com/astral-sh/uv) - Modern Python package manager
- OpenAI API Key

### 2. Setup

```bash
cd ~/.config/nl2cmd
uv sync
export OPENAI_API_KEY="your-api-key-here"
```

### 3. Usage

#### Command Line Mode
```bash
# Generate command directly
uv run python -m nl2cmd "list all Python files in current directory"

# Dry run mode (show only, don't execute)
uv run python -m nl2cmd "delete all .log files" --dry-run

# Interactive mode
uv run python -m nl2cmd --interactive
```

#### Kitty Hotkey Integration
Press `Cmd+L` in Kitty to start interactive mode!

## Usage Examples

### File Operations
```bash
# Input: "find all files larger than 10MB"
# Output: find . -type f -size +10M -exec ls -lh {} \;

# Input: "rename all .txt files to .md"
# Output: for file in *.txt; do mv "$file" "${file%.txt}.md"; done
```

### Git Operations
```bash
# Input: "commit all changes with message fix bug"
# Output: git add . && git commit -m "fix bug"

# Input: "show recent commit history"
# Output: git log --oneline -10
```

### System Management
```bash
# Input: "restart nginx service"
# Output: sudo systemctl restart nginx

# Input: "check processes on port 80"
# Output: lsof -i :80
```

## Configuration

### Environment Variables
```bash
export OPENAI_API_KEY="your-api-key"
export OPENAI_BASE_URL="https://api.openai.com/v1"  # Optional
export OPENAI_MODEL="gpt-4"                       # Optional
```

### Config File
User config location: `~/.config/nl2cmd/user.json`

```json
{
  "llm": {
    "provider": "openai",
    "api_key": "${OPENAI_API_KEY}",
    "base_url": "https://api.openai.com/v1",
    "model": "gpt-4",
    "timeout": 30
  },
  "safety": {
    "danger_commands": [
      "rm -rf /",
      "sudo rm -rf",
      "format",
      "fdisk"
    ],
    "require_confirmation": true
  }
}
```

## Security Features

### Dangerous Command Detection
Automatically detects dangerous operations:
- Destructive deletion like `rm -rf /`
- Disk operations like `format`, `fdisk`
- Low-level device operations like `dd`
- System shutdown/restart commands

### Confirmation Mechanism
- Dangerous commands require double confirmation
- All commands are previewed before execution
- Supports dry-run mode to check command effects

## Terminal Integration

### Kitty Integration
Pre-configured for seamless Kitty integration:

- **Hotkey**: `Cmd+L` starts interactive mode
- **Theme**: Matches Desert theme colors
- **Overlay**: Launches in current terminal context

### Shell Integration
Create shell aliases for convenience:

```bash
# ~/.zshrc or ~/.bashrc
alias nl2cmd='cd ~/.config/nl2cmd && uv run python -m nl2cmd'
```

## Development

### Project Structure
```
nl2cmd/
├── pyproject.toml        # uv project config
├── src/nl2cmd/          # source code
│   ├── __init__.py
│   ├── cli.py           # CLI interface
│   ├── config.py        # config management
│   ├── core.py          # core executor
│   ├── llm_client.py    # LLM client
│   └── utils.py         # utility functions
├── config/              # config files
└── README.md
```

### Development Workflow
```bash
# Activate dev environment
source .venv/bin/activate

# Code quality checks
uv run ruff check src/
uv run ruff format src/
uv run mypy src/

# Run tests
uv run pytest tests/
```

## Command Line Options

```
usage: nl2cmd [-h] [--dry-run] [--interactive] [--config] [--no-color] [--version] [query]

Natural Language to Command Line Tool

positional arguments:
  query                  Natural language description of command

optional arguments:
  -h, --help            Show help message
  --dry-run, -n         Show command only, don't execute
  --interactive, -i     Interactive mode
  --config CONFIG       Specify config file path
  --no-color            Disable color output
  --version             Show version info
```

---

**Tip**: Use `--dry-run` mode first to get familiar with the tool before executing commands.