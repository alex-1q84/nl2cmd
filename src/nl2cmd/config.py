"""Configuration management using built-in packages."""

import json
import os
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Dict, Optional, cast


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

    danger_commands: Optional[list[Any]] = None
    require_confirmation: bool = True

    def __post_init__(self) -> None:
        if self.danger_commands is None:
            self.danger_commands = [
                "rm -rf",
                "sudo",
                "format",
                "fdisk",
                ":(){ :|:& };:",
            ]


@dataclass
class ClipboardConfig:
    """Clipboard configuration for command copying."""

    enabled: bool = False
    show_feedback: bool = True
    silent_on_error: bool = True


@dataclass
class AppConfig:
    """Main application configuration."""

    llm: Optional[LLMConfig] = None
    safety: Optional[SafetyConfig] = None
    clipboard: Optional[ClipboardConfig] = None

    def __post_init__(self) -> None:
        if self.llm is None:
            self.llm = LLMConfig()
        if self.safety is None:
            self.safety = SafetyConfig()
        if self.clipboard is None:
            self.clipboard = ClipboardConfig()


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
            try:
                with open(user_config_path, encoding="utf-8") as f:
                    user_data = self._parse_json_with_comments(f.read())
                    self._update_config(config, user_data)
            except (json.JSONDecodeError, Exception) as e:
                # If JSON parsing fails, try to extract only JSON part
                try:
                    with open(user_config_path, encoding="utf-8") as f:
                        content = f.read()
                        # Find JSON part (starts after comments)
                        json_start = content.find("{")
                        if json_start >= 0:
                            json_part = content[json_start:]
                            user_data = json.loads(json_part)
                            self._update_config(config, user_data)
                        else:
                            print(
                                f"警告: 无法解析配置文件 {user_config_path}: {e}",
                                file=sys.stderr,
                            )
                except Exception:
                    print(
                        f"警告: 无法解析配置文件 {user_config_path}: {e}",
                        file=sys.stderr,
                    )

        # Override with environment variables
        if api_key := os.getenv("NL2CMD_API_KEY"):
            if config.llm:
                config.llm.api_key = api_key
        if base_url := os.getenv("NL2CMD_BASE_URL"):
            if config.llm:
                config.llm.base_url = base_url
        if model := os.getenv("NL2CMD_MODEL"):
            if config.llm:
                config.llm.model = model

        return config

    def _parse_json_with_comments(self, content: str) -> Dict[str, Any]:
        """Parse JSON content with comments."""
        # Remove lines that start with #
        lines = content.split("\n")
        json_lines = []
        for line in lines:
            stripped = line.strip()
            if stripped and not stripped.startswith("#"):
                json_lines.append(line)

        return cast(Dict[str, Any], json.loads("\n".join(json_lines)))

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

        if "clipboard" in data:
            for key, value in data["clipboard"].items():
                if hasattr(config.clipboard, key):
                    setattr(config.clipboard, key, value)

    def save_user_config(self, config: AppConfig) -> None:
        """Save user configuration to file."""
        user_config_path = self.config_dir / "user.json"
        config_dict = asdict(config)

        with open(user_config_path, "w", encoding="utf-8") as f:
            json.dump(config_dict, f, indent=2, ensure_ascii=False)

    def get_default_config_path(self) -> Path:
        """Get default configuration file path."""
        # First try user config directory
        user_default = self.config_dir / "default.json"
        if user_default.exists():
            return user_default

        # Fall back to project config directory
        try:
            # Get the package directory and find the project config
            import nl2cmd

            package_dir = Path(nl2cmd.__file__).parent
            project_default = package_dir.parent.parent / "config" / "default.json"
            if project_default.exists():
                return project_default
        except Exception:
            pass

        # Finally try current working directory
        cwd_default = Path.cwd() / "config" / "default.json"
        if cwd_default.exists():
            return cwd_default

        # Return user default path even if it doesn't exist (for creation)
        return user_default

    def get_user_config_path(self) -> Path:
        """Get user configuration file path."""
        return self.config_dir / "user.json"

    def ensure_user_config_exists(self) -> Path:
        """Ensure user configuration file exists, create from template if not."""
        user_config_path = self.get_user_config_path()

        if not user_config_path.exists():
            # Create user config from default template
            self.create_default_user_config(user_config_path)

        return user_config_path

    def create_default_user_config(self, user_config_path: Path) -> None:
        """Create default user configuration file with comments."""
        default_config_path = self.get_default_config_path()

        # Fallback default configuration if file doesn't exist
        default_config = {
            "llm": {
                "provider": "openai",
                "api_key": "",
                "base_url": "https://api.openai.com/v1",
                "model": "gpt-4",
                "timeout": 30,
            },
            "safety": {
                "danger_commands": [
                    "rm -rf",
                    "sudo",
                    "format",
                    "fdisk",
                    ":(){ :|:& };:",
                ],
                "require_confirmation": True,
            },
            "clipboard": {
                "enabled": False,
                "show_feedback": True,
                "silent_on_error": True,
            },
        }

        try:
            # Try to read default configuration from file
            if default_config_path.exists():
                with open(default_config_path, encoding="utf-8") as f:
                    default_config = json.load(f)

            # Create user configuration directory if not exists
            user_config_path.parent.mkdir(parents=True, exist_ok=True)

            # Create user configuration with comments
            self._create_config_with_comments(user_config_path, default_config)

        except Exception as e:
            raise RuntimeError(f"创建用户配置文件失败: {e}") from e

    def _create_config_with_comments(
        self, user_config_path: Path, default_config: Dict[str, Any]
    ) -> None:
        """Create configuration file with helpful comments."""
        comment_template = """# nl2cmd 用户配置文件
#
# 配置说明：
# - api_key: 设置您的 OpenAI API 密钥 (必需)
# - base_url: API 基础URL，支持 OpenAI 兼容的服务
# - model: 使用的语言模型
# - timeout: API 请求超时时间（秒）
#
# 示例配置：
# {
#   "llm": {
#     "api_key": "sk-your-openai-api-key-here",
#     "base_url": "https://api.openai.com/v1",
#     "model": "gpt-4"
#   },
#   "safety": {
#     "require_confirmation": true,
#     "danger_commands": ["rm -rf /", "sudo rm", "format", "fdisk"]
#   }
# }
"""

        # Write comments first
        with open(user_config_path, "w", encoding="utf-8") as f:
            f.write(comment_template)

        # Append JSON configuration
        with open(user_config_path, "a", encoding="utf-8") as f:
            json.dump(default_config, f, indent=2, ensure_ascii=False)

    def get_config_file_info(self) -> Dict[str, Any]:
        """Get information about configuration files."""
        user_config_path = self.get_user_config_path()
        default_config_path = self.get_default_config_path()

        return {
            "config_dir": str(self.config_dir),
            "user_config": str(user_config_path),
            "user_config_exists": user_config_path.exists(),
            "default_config": str(default_config_path),
            "default_config_exists": default_config_path.exists(),
        }
