"""Simplified utility functions using built-in packages."""

import os
import platform
import shutil
import subprocess
import sys
from typing import Any, Dict, List, Optional, Tuple


# Simple color output class
class Colors:
    """ANSI color codes for terminal output."""

    RED = "\033[91m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    BLUE = "\033[94m"
    MAGENTA = "\033[95m"
    CYAN = "\033[96m"
    WHITE = "\033[97m"
    BOLD = "\033[1m"
    END = "\033[0m"

    @staticmethod
    def supports_color() -> bool:
        """Check if terminal supports color output."""
        return (
            hasattr(sys.stderr, "isatty")
            and sys.stderr.isatty()
            and platform.system() != "Windows"
        )


def colored_print(
    text: str,
    color: str = Colors.WHITE,
    use_color: Optional[bool] = None,
    file: Any = None,
) -> None:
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
    NL2CMD_API_KEY     API 密钥 (必需)
    NL2CMD_BASE_URL    API 基础URL (可选)
    NL2CMD_MODEL       使用的模型 (可选)
    """


def get_current_context() -> Dict[str, Any]:
    """Get current system context using built-in packages."""
    try:
        cwd = os.getcwd()

        # Check if current directory or any parent directory contains .git
        def find_git_dir(path: str) -> bool:
            current = path
            while True:
                if os.path.exists(os.path.join(current, ".git")):
                    return True
                parent = os.path.dirname(current)
                if parent == current:  # Reached root directory
                    break
                current = parent
            return False

        is_git = find_git_dir(cwd)

        # Get current user
        username = os.getenv("USER", os.getenv("USERNAME", "unknown"))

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
            "error": str(e),
        }


def format_simple_command_output(
    command: str, explanation: str = "", safety_level: str = "safe"
) -> str:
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


def detect_editor() -> str:
    """Detect available text editor with priority order.

    Priority:
    1. EDITOR environment variable
    2. VISUAL environment variable
    3. Common editors detection (code, vim, nano, emacs)
    4. nano as final fallback

    Returns:
        Editor command string
    """
    # Priority 1: Check EDITOR environment variable
    editor = os.getenv("EDITOR")
    if editor and editor.strip():
        return editor.strip()

    # Priority 2: Check VISUAL environment variable
    editor = os.getenv("VISUAL")
    if editor and editor.strip():
        return editor.strip()

    # Priority 3: Check for common editors
    common_editors = [
        "code",  # VS Code
        "vim",  # Vim
        "nano",  # Nano
        "emacs",  # Emacs
        "vi",  # Vi
        "notepad",  # Windows Notepad
        "gedit",  # GNOME Text Editor
        "kate",  # KDE Advanced Text Editor
        "subl",  # Sublime Text
        "atom",  # Atom
    ]

    for editor in common_editors:
        if shutil.which(editor):
            return editor

    # Priority 4: Fallback to nano (should be available on most systems)
    return "nano"


def open_editor(file_path: str, editor: Optional[str] = None) -> bool:
    """Open file with specified editor and wait for completion.

    Args:
        file_path: Path to the file to open
        editor: Editor command (optional, will auto-detect if not provided)

    Returns:
        True if editor was opened successfully, False otherwise
    """
    if not editor:
        editor = detect_editor()

    try:
        # Run editor and wait for it to complete
        result = subprocess.run([editor, file_path], check=True)
        return result.returncode == 0
    except FileNotFoundError:
        print(f"错误: 找不到编辑器 '{editor}'", file=sys.stderr)
        return False
    except subprocess.SubprocessError as e:
        print(f"错误: 启动编辑器失败: {e}", file=sys.stderr)
        return False
    except Exception as e:
        print(f"错误: 意外错误: {e}", file=sys.stderr)
        return False


def get_editor_info() -> Dict[str, Any]:
    """Get information about detected editor.

    Returns:
        Dictionary containing editor information
    """
    editor = detect_editor()

    return {
        "editor": editor,
        "available": shutil.which(editor) is not None,
        "editor_env": os.getenv("EDITOR", "未设置"),
        "visual_env": os.getenv("VISUAL", "未设置"),
        "os_platform": platform.system(),
    }


def check_command_safety(
    command: str, danger_patterns: Optional[List[str]] = None
) -> str:
    """Check if command is safe to execute.

    Returns:
        'safe' - Command appears safe
        'warning' - Command needs caution
        'danger' - Command is dangerous
    """
    if not command:
        return "safe"

    if danger_patterns is None:
        danger_patterns = [
            "rm -rf /",
            "sudo rm -rf",
            "format",
            "fdisk",
            "mkfs",
            "dd if=/dev/zero",
            ":(){ :|;& };:",
            "chmod -R 777 /",
            "shutdown",
            "reboot",
            "halt",
            "> /dev/sda",
            "mv ~ /dev/null",
        ]

    command_lower = command.lower()

    # Check for extremely dangerous patterns
    for pattern in danger_patterns:
        if pattern in command_lower:
            return "danger"

    # Check for potentially risky commands
    risky_patterns = [
        "rm -rf",
        "sudo rm",
        "sudo",
        "chmod 777",
        "chmod -r",
        "chown",
        "dd if=",
        "find . -delete",
        "git clean -fd",
        "git reset --hard",
    ]

    for pattern in risky_patterns:
        if pattern in command_lower:
            return "warning"

    return "safe"


def validate_command_syntax(command: str) -> Tuple[bool, str]:
    """Basic command syntax validation."""
    if not command.strip():
        return False, "空命令"

    # Check for basic shell injection patterns
    suspicious_patterns = ["; rm", "&& rm", "| rm", "`rm", "$(rm", "rm *.*", "rm -rf *"]

    for pattern in suspicious_patterns:
        if pattern in command.lower():
            return False, f"检测到可疑模式: {pattern}"

    return True, "命令语法看起来有效"


def get_safety_suggestions(command: str) -> List[str]:
    """Get safety suggestions for the command."""
    suggestions = []
    command_lower = command.lower()

    if "rm -rf" in command_lower:
        suggestions.append("考虑使用 'rm -i' 进行交互式删除")
        suggestions.append("仔细检查目标路径")

    if "sudo" in command_lower:
        suggestions.append("确保理解命令的完整影响")
        suggestions.append("考虑是否真的需要 sudo 权限")

    if "chmod 777" in command_lower:
        suggestions.append("考虑使用更严格的权限，如 755 或 644")

    if "dd" in command_lower and "if=" in command_lower:
        suggestions.append("仔细检查输入输出文件")
        suggestions.append("考虑添加 'bs=4M' 提高性能")

    return suggestions


def copy_to_clipboard(text: str, silent: bool = True) -> bool:
    """Copy text to clipboard.

    Args:
        text: Text to copy
        silent: Whether to handle errors silently

    Returns:
        bool: True if copy was successful, False otherwise
    """
    if not text:
        return False

    try:
        import pyperclip  # type: ignore[import-untyped]

        pyperclip.copy(text)
        return True
    except ImportError:
        if not silent:
            colored_print(
                "错误: 未安装 pyperclip 库，请运行: pip install pyperclip",
                Colors.RED,
                file=sys.stderr,
            )
        return False
    except Exception as e:
        if not silent:
            colored_print(
                f"警告: 无法访问剪贴板: {e}",
                Colors.YELLOW,
                file=sys.stderr,
            )
        return False
