"""Utility functions using built-in packages."""

import os
import platform
import sys
import textwrap
from typing import Any, Dict


# Simple color output class (替代 rich)
class Colors:
    """ANSI color codes for terminal output."""
    RED = '\033[91m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    MAGENTA = '\033[95m'
    CYAN = '\033[96m'
    WHITE = '\033[97m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'
    DIM = '\033[2m'
    END = '\033[0m'

    @staticmethod
    def supports_color() -> bool:
        """Check if terminal supports color output."""
        return (
            hasattr(sys.stderr, "isatty") and sys.stderr.isatty() and
            platform.system() != 'Windows'
        )


def colored_print(text: str, color: str = Colors.WHITE, use_color: bool = None) -> None:
    """Print text with color."""
    if use_color is None:
        use_color = Colors.supports_color()

    if use_color:
        print(f"{color}{text}{Colors.END}")
    else:
        print(text)


def colored_input(prompt: str, color: str = Colors.GREEN, use_color: bool = None) -> str:
    """Get input with colored prompt."""
    if use_color is None:
        use_color = Colors.supports_color()

    if use_color:
        return input(f"{color}{prompt}{Colors.END}")
    else:
        return input(prompt)


def format_box(text: str, width: int = 60, title: str = "", color: str = Colors.BLUE) -> str:
    """Create a text box with formatted content."""
    if not text:
        return ""

    wrapped_lines = textwrap.wrap(text, width=width - 4)
    if not wrapped_lines:
        return ""

    max_len = max(width - 4, max(len(line) for line in wrapped_lines))
    total_width = max_len + 4

    # Build box
    border = "+" + "-" * total_width + "+"
    result = [border]

    if title:
        title_line = f"| {title.center(max_len)} |"
        result.append(title_line)
        result.append("+" + "-" * total_width + "+")

    for line in wrapped_lines:
        result.append(f"| {line.ljust(max_len)} |")

    result.append(border)

    return "\n".join(result)


def format_command_output(command: str, explanation: str, safety_level: str = "safe") -> str:
    """Format command output for display."""
    result = []

    # Safety level indicator
    safety_icons = {
        "safe": "✅",
        "warning": "⚠️",
        "danger": "❌",
        "error": "💥"
    }

    icon = safety_icons.get(safety_level, "❓")

    result.append(f"{icon} 安全级别: {safety_level}")
    result.append("")

    # Command section
    result.append(f"{Colors.BOLD}生成的命令:{Colors.END}")
    result.append(f"{Colors.CYAN}{command}{Colors.END}")
    result.append("")

    # Explanation section
    result.append(f"{Colors.BOLD}说明:{Colors.END}")
    result.append(explanation)

    return "\n".join(result)


def confirm_action(message: str, default: bool = False) -> bool:
    """Get user confirmation."""
    suffix = " [Y/n]" if default else " [y/N]"

    while True:
        try:
            response = colored_input(f"{message}{suffix}", Colors.YELLOW).lower().strip()

            if not response:
                return default

            if response in ['y', 'yes', '是', '确认']:
                return True
            elif response in ['n', 'no', '否', '取消']:
                return False
            else:
                colored_print("请输入 y/yes 或 n/no", Colors.YELLOW)

        except (EOFError, KeyboardInterrupt):
            return False


def get_current_context() -> Dict[str, Any]:
    """Get current system context using built-in packages."""
    try:
        cwd = os.getcwd()
        is_git = os.path.exists(os.path.join(cwd, '.git'))

        # Get current user
        username = os.getenv('USER', os.getenv('USERNAME', 'unknown'))

        # Get OS info
        os_info = f"{platform.system()} {platform.release()}"

        # Current directory info
        try:
            dir_contents = len(os.listdir(cwd))
        except Exception:
            dir_contents = 0

        return {
            "current_directory": cwd,
            "is_git_repo": is_git,
            "username": username,
            "os_info": os_info,
            "directory_contents_count": dir_contents
        }
    except Exception as e:
        return {
            "current_directory": "unknown",
            "is_git_repo": False,
            "username": "unknown",
            "os_info": "unknown",
            "directory_contents_count": 0,
            "error": str(e)
        }


def format_help_text() -> str:
    """Format help text for the tool."""
    return """
🤖 自然语言转命令行工具

使用方法:
    nl2cmd "列出当前目录下所有Python文件"
    nl2cmd "重启nginx服务" --dry-run
    nl2cmd --interactive

选项:
    query              自然语言描述的命令需求
    --dry-run, -n      只显示命令，不执行
    --interactive, -i  交互模式
    --config           指定配置文件路径
    --help, -h         显示此帮助信息

示例:
    nl2cmd "查找所有大于10MB的文件"
    nl2cmd "提交Git更改，消息是fix bug"
    nl2cmd "创建名为test的目录并进入"

环境变量:
    OPENAI_API_KEY     OpenAI API密钥 (必需)
    OPENAI_BASE_URL    OpenAI API基础URL (可选)
    OPENAI_MODEL       使用的模型 (默认: gpt-4)

配置文件:
    ~/.config/nl2cmd/user.json    用户配置文件
    ~/.config/nl2cmd/history.json 命令历史记录
    """


def truncate_text(text: str, max_length: int = 100, suffix: str = "...") -> str:
    """Truncate text to specified length."""
    if len(text) <= max_length:
        return text

    return text[:max_length - len(suffix)] + suffix


def format_time(seconds: float) -> str:
    """Format execution time in human readable format."""
    if seconds < 1:
        return f"{seconds * 1000:.0f}ms"
    elif seconds < 60:
        return f"{seconds:.2f}s"
    else:
        minutes = int(seconds // 60)
        remaining = seconds % 60
        return f"{minutes}m {remaining:.2f}s"
