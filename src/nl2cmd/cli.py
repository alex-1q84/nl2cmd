"""Simplified command line interface for pure command generation."""

import argparse
import sys
from pathlib import Path
from typing import Any

from .config import ConfigManager
from .llm_client import SimpleLLMClient
from .utils import (
    Colors,
    colored_print,
    copy_to_clipboard,
    format_help_text,
    get_current_context,
    open_editor,
)


def create_parser() -> argparse.ArgumentParser:
    """Create command line argument parser."""
    parser = argparse.ArgumentParser(
        prog="nl2cmd",
        description="自然语言转命令行工具 - 纯命令生成器",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=format_help_text(),
    )

    parser.add_argument("query", nargs="?", help="自然语言描述的命令需求")

    parser.add_argument("--explain", action="store_true", help="显示命令说明")

    parser.add_argument("--safe", action="store_true", help="显示安全警告（危险操作）")

    parser.add_argument("--config", type=str, help="指定配置文件路径")

    parser.add_argument("--no-color", action="store_true", help="禁用彩色输出")

    parser.add_argument(
        "--edit-config", action="store_true", help="打开编辑器编辑用户配置文件"
    )

    parser.add_argument("--version", action="version", version="nl2cmd 0.1.0")

    return parser


def check_dependencies() -> bool:
    """Check if required dependencies are available."""
    try:
        import openai  # noqa: F401

        return True
    except ImportError:
        print("错误: 缺少 openai 依赖包")
        print("请运行: uv add openai")
        return False


def edit_config_file(config_manager: ConfigManager, use_color: bool = True) -> None:
    """Edit user configuration file in default editor."""
    try:
        # Ensure user config file exists
        user_config_path = config_manager.ensure_user_config_exists()

        # Open editor
        if open_editor(str(user_config_path)):
            if use_color:
                colored_print(f"配置文件已打开: {user_config_path}", Colors.GREEN)
            else:
                print(f"配置文件已打开: {user_config_path}")
        else:
            if use_color:
                colored_print("错误: 无法打开编辑器", Colors.RED, file=sys.stderr)
            else:
                print("错误: 无法打开编辑器", file=sys.stderr)
            sys.exit(1)

    except Exception as e:
        if use_color:
            colored_print(f"错误: {e}", Colors.RED, file=sys.stderr)
        else:
            print(f"错误: {e}", file=sys.stderr)
        sys.exit(1)


def format_command_result(
    command: str,
    explanation: str,
    safety_level: str,
    show_explain: bool = False,
    show_safe: bool = False,
    use_color: bool = True,
) -> str:
    """Format command output based on flags."""
    if not command:
        return ""

    lines = [command]

    # Add explanation if requested
    if show_explain and explanation:
        lines.append(f"# {explanation}")

    # Add safety warning if requested and needed
    if show_safe and safety_level in ["danger", "warning"]:
        warning_msg = "危险操作" if safety_level == "danger" else "需要注意安全"
        lines.append(f"# [警告] {warning_msg}")

    return "\n".join(lines)


def generate_command(
    query: str,
    config: Any,
    show_explain: bool = False,
    show_safe: bool = False,
    use_color: bool = True,
) -> str:
    """Generate command from query."""
    try:
        # Get current context
        context = get_current_context()
        if context.get("current_directory") != "unknown" and use_color:
            print(f"📍 {context['current_directory']}", file=sys.stderr)

        # Generate command
        llm_client = SimpleLLMClient(config.llm)
        result = llm_client.generate_command(query, context)

        if not result["command"]:
            # Silent error handling
            return ""

        # Format and return result
        return format_command_result(
            result["command"],
            result["explanation"],
            result["safety_level"],
            show_explain,
            show_safe,
            use_color,
        )

    except Exception:
        # Silent error handling - don't expose error details
        return ""


def main() -> None:
    """Main entry point."""
    # Parse arguments
    parser = create_parser()
    args = parser.parse_args()

    # Determine color usage
    use_color = not args.no_color and Colors.supports_color()

    # Handle --edit-config flag
    if args.edit_config:
        config_manager = ConfigManager()
        edit_config_file(config_manager, use_color)
        return

    # Check if query is provided
    if not args.query:
        if use_color:
            colored_print("错误: 请提供命令描述", Colors.RED, file=sys.stderr)
        else:
            print("错误: 请提供命令描述", file=sys.stderr)
        parser.print_help()
        sys.exit(1)

    try:
        # Check dependencies
        if not check_dependencies():
            sys.exit(1)

        # Load configuration
        config_manager = ConfigManager()
        if args.config:
            # Custom config path
            config_path = Path(args.config)
            if config_path.exists():
                with open(config_path, encoding="utf-8") as f:
                    import json

                    json.load(f)  # Custom config loading would go here

        config = config_manager.load_config()

        # Check API key
        if not config.llm or not config.llm.api_key:
            error_msg = "未设置 NL2CMD API Key"
            if use_color:
                colored_print(f"错误: {error_msg}", Colors.RED, file=sys.stderr)
                colored_print(
                    "请设置环境变量: export NL2CMD_API_KEY='your-api-key'",
                    Colors.YELLOW,
                    file=sys.stderr,
                )
                colored_print(
                    "或在配置文件中设置: ~/.config/nl2cmd/user.json",
                    Colors.YELLOW,
                    file=sys.stderr,
                )
            else:
                print(f"错误: {error_msg}", file=sys.stderr)
                print(
                    "请设置环境变量: export NL2CMD_API_KEY='your-api-key'",
                    file=sys.stderr,
                )
                print("或在配置文件中设置: ~/.config/nl2cmd/user.json", file=sys.stderr)
            sys.exit(1)

        # Generate and output command
        command_output = generate_command(
            args.query, config, args.explain, args.safe, use_color
        )

        if command_output:
            print(command_output)

            # Clipboard copy logic
            clipboard_config = config.clipboard
            if clipboard_config and clipboard_config.enabled:
                # Extract pure command (remove explanations and warnings)
                command = command_output.split("\n")[0]

                # Execute copy
                silent = clipboard_config.silent_on_error
                success = copy_to_clipboard(command, silent=silent)

                # Show feedback
                if success and clipboard_config.show_feedback:
                    if use_color:
                        colored_print(
                            "✓ 命令已复制到剪贴板",
                            Colors.GREEN,
                            file=sys.stderr,
                        )
                    else:
                        print("命令已复制到剪贴板", file=sys.stderr)
        else:
            sys.exit(1)

    except KeyboardInterrupt:
        if use_color:
            colored_print("操作已取消", Colors.YELLOW, file=sys.stderr)
        else:
            print("操作已取消", file=sys.stderr)
        sys.exit(0)
    except Exception:
        # Silent error handling for production use
        sys.exit(1)


if __name__ == "__main__":
    main()
