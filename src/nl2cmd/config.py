"""Configuration management using built-in packages."""

import json
import os
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Dict, Optional


@dataclass
class LLMConfig:
    """LLM configuration using dataclass instead of pydantic."""
    provider: str = "openai"
    api_key: str = ""
    base_url: str = "https://api.openai.com/v1"
    model: str = "gpt-4"
    timeout: int = 30


@dataclass
class SafetyConfig:
    """Safety configuration for command execution."""
    danger_commands: list = None
    require_confirmation: bool = True

    def __post_init__(self):
        if self.danger_commands is None:
            self.danger_commands = ["rm -rf", "sudo", "format", "fdisk", ":(){ :|:& };:"]


@dataclass
class AppConfig:
    """Main application configuration."""
    llm: LLMConfig = None
    safety: SafetyConfig = None

    def __post_init__(self):
        if self.llm is None:
            self.llm = LLMConfig()
        if self.safety is None:
            self.safety = SafetyConfig()


class ConfigManager:
    """Configuration manager using built-in packages."""

    def __init__(self, config_dir: Optional[Path] = None):
        self.config_dir = config_dir or Path.home() / ".config" / "nl2cmd"
        self.config_dir.mkdir(parents=True, exist_ok=True)

    def load_config(self) -> AppConfig:
        """Load configuration from multiple sources."""
        config = AppConfig()

        # Load user config file
        user_config_path = self.config_dir / "user.json"
        if user_config_path.exists():
            with open(user_config_path, encoding='utf-8') as f:
                user_data = json.load(f)
                self._update_config(config, user_data)

        # Override with environment variables
        if api_key := os.getenv("OPENAI_API_KEY"):
            config.llm.api_key = api_key
        if base_url := os.getenv("OPENAI_BASE_URL"):
            config.llm.base_url = base_url
        if model := os.getenv("OPENAI_MODEL"):
            config.llm.model = model

        return config

    def _update_config(self, config: AppConfig, data: Dict[str, Any]) -> None:
        """Recursively update configuration object."""
        if "llm" in data:
            for key, value in data["llm"].items():
                if hasattr(config.llm, key):
                    setattr(config.llm, key, value)

        if "safety" in data:
            for key, value in data["safety"].items():
                if hasattr(config.safety, key):
                    setattr(config.safety, key, value)

    def save_user_config(self, config: AppConfig) -> None:
        """Save user configuration to file."""
        user_config_path = self.config_dir / "user.json"
        config_dict = asdict(config)

        with open(user_config_path, 'w', encoding='utf-8') as f:
            json.dump(config_dict, f, indent=2, ensure_ascii=False)

    def get_default_config_path(self) -> Path:
        """Get default configuration file path."""
        return self.config_dir / "default.json"
