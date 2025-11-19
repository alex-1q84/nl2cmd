"""Simplified utility functions using built-in packages."""

import os
import platform
import sys
from typing import Any, Dict


# Simple color output class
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
    END = '\033[0m'

    @staticmethod
    def supports_color() -> bool:
        """Check if terminal supports color output."""
        return (
            hasattr(sys.stderr, "isatty") and sys.stderr.isatty() and
            platform.system() != 'Windows'
        )


def colored_print(text: str, color: str = Colors.WHITE, use_color: bool = None, file=None) -> None:
    """Print text with color."""
    if use_color is None:
        use_color = Colors.supports_color()

    if use_color:
        print(f"{color}{text}{Colors.END}", file=file)
    else:
        print(text, file=file)


def format_help_text() -> str:
    """Format simplified help text."""
    return """
🤖 自然语言转命令行工具 - 纯命令生成器

使用方法:
    nl2cmd "查找所有大于10MB的文件"
    nl2cmd "重启nginx服务" --explain
    nl2cmd "删除所有log文件" --safe

选项:
    query              自然语言描述的命令需求
    --explain          显示命令说明
    --safe             显示安全警告（危险操作）
    --config           指定配置文件路径
    --no-color         禁用彩色输出
    --help, -h         显示此帮助信息

示例:
    nl2cmd "创建名为test的目录"
    nl2cmd "查看端口80的进程" --explain
    nl2cmd "格式化磁盘" --safe

输出格式:
    默认: 只输出命令
    --explain: 命令 + 简要说明 (以 # 开头)
    --safe: 危险命令 + 安全警告 (以 # [警告] 开头)

环境变量:
    OPENAI_API_KEY     OpenAI API 密钥 (必需)
    OPENAI_BASE_URL    OpenAI API 基础URL (可选)
    OPENAI_MODEL       使用的模型 (可选)
    """


def get_current_context() -> Dict[str, Any]:
    """Get current system context using built-in packages."""
    try:
        cwd = os.getcwd()
        is_git = os.path.exists(os.path.join(cwd, '.git'))

        # Get current user
        username = os.getenv('USER', os.getenv('USERNAME', 'unknown'))

        # Get OS info
        os_info = f"{platform.system()} {platform.release()}"

        return {
            "current_directory": cwd,
            "is_git_repo": is_git,
            "username": username,
            "os_info": os_info,
        }
    except Exception as e:
        return {
            "current_directory": "unknown",
            "is_git_repo": False,
            "username": "unknown",
            "os_info": "unknown",
            "error": str(e)
        }


def format_simple_command_output(command: str, explanation: str = "", safety_level: str = "safe") -> str:
    """Simple command output formatter - kept for compatibility."""
    if not command:
        return ""

    result = [command]

    if explanation:
        result.append(f"# {explanation}")

    if safety_level in ["danger", "warning"]:
        warning_msg = "危险操作" if safety_level == "danger" else "需要注意安全"
        result.append(f"# [警告] {warning_msg}")

    return "\n".join(result)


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
