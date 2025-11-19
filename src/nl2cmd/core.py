"""Simplified safety checking functions using built-in packages."""

from typing import List


def check_command_safety(command: str, danger_patterns: List[str] = None) -> str:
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
            "mv ~ /dev/null"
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
        "git reset --hard"
    ]

    for pattern in risky_patterns:
        if pattern in command_lower:
            return "warning"

    return "safe"


def validate_command_syntax(command: str) -> tuple[bool, str]:
    """Basic command syntax validation."""
    if not command.strip():
        return False, "空命令"

    # Check for basic shell injection patterns
    suspicious_patterns = [
        "; rm",
        "&& rm",
        "| rm",
        "`rm",
        "$(rm",
        "rm *.*",
        "rm -rf *"
    ]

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
