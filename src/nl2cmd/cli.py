"""Command line interface using built-in argparse and formatting."""

import argparse
import sys
from pathlib import Path

from .config import ConfigManager
from .core import CommandExecutor
from .llm_client import SimpleLLMClient
from .utils import (
    Colors,
    colored_input,
    colored_print,
    confirm_action,
    format_box,
    format_command_output,
    format_help_text,
    format_time,
    get_current_context,
)


def create_parser() -> argparse.ArgumentParser:
    """Create command line argument parser."""
    parser = argparse.ArgumentParser(
        prog="nl2cmd",
        description="🤖 自然语言转命令行工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=format_help_text()
    )

    parser.add_argument(
        "query",
        nargs="?",
        help="自然语言描述的命令需求"
    )

    parser.add_argument(
        "--dry-run", "-n",
        action="store_true",
        help="只显示命令，不执行"
    )

    parser.add_argument(
        "--interactive", "-i",
        action="store_true",
        help="交互模式"
    )

    parser.add_argument(
        "--config",
        type=str,
        help="指定配置文件路径"
    )

    parser.add_argument(
        "--no-color",
        action="store_true",
        help="禁用彩色输出"
    )

    parser.add_argument(
        "--version",
        action="version",
        version="nl2cmd 0.1.0"
    )

    return parser


def check_dependencies() -> bool:
    """Check if required dependencies are available."""
    try:
        import openai  # noqa: F401
        return True
    except ImportError:
        colored_print("错误: 缺少 openai 依赖包", Colors.RED)
        colored_print("请运行: uv add openai", Colors.YELLOW)
        return False


def display_welcome() -> None:
    """Display welcome message."""
    welcome_text = "🤖 自然语言命令助手"
    colored_print(format_box(welcome_text, title="欢迎使用 nl2cmd"), Colors.CYAN)
    colored_print("输入自然语言描述，我来帮您生成对应的命令行命令", Colors.BLUE)
    colored_print("输入 'quit', 'exit' 或 'q' 退出程序\n", Colors.YELLOW)


def display_result(result: dict, use_color: bool = True) -> None:
    """Display command generation result."""
    if not result["command"]:
        colored_print("❌ 无法生成命令", Colors.RED if use_color else None)
        if result.get("explanation"):
            colored_print(f"原因: {result['explanation']}", Colors.RED if use_color else None)
        return

    # Display formatted output
    output = format_command_output(
        result["command"],
        result["explanation"],
        result["safety_level"]
    )

    if use_color:
        print(output)
    else:
        # Strip color codes for non-color output
        import re
        ansi_escape = re.compile(r'\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])')
        print(ansi_escape.sub('', output))

    # Display confidence
    if result.get("confidence"):
        confidence_text = f"置信度: {result['confidence']:.0%}"
        colored_print(f"\n{confidence_text}", Colors.BLUE if use_color else None)


def handle_single_command(
    query: str,
    llm_client: SimpleLLMClient,
    executor: CommandExecutor,
    dry_run: bool = False,
    use_color: bool = True
) -> bool:
    """Handle single command generation and execution."""
    try:
        # Get current context
        context = get_current_context()
        if context.get("current_directory") != "unknown":
            colored_print(f"📍 当前目录: {context['current_directory']}", Colors.CYAN if use_color else None)

        # Generate command
        colored_print("🤔 正在思考中...", Colors.YELLOW if use_color else None)
        result = llm_client.generate_command(query, context)

        # Display result
        display_result(result, use_color)

        if not result["command"]:
            return False

        # Safety check
        safety_level = result.get("safety_level", "safe")
        if safety_level == "danger":
            colored_print("\n⚠️  危险操作！", Colors.RED if use_color else None)
            if not confirm_action("确认要执行此危险命令吗？", default=False):
                colored_print("已取消执行", Colors.YELLOW if use_color else None)
                return False
        elif safety_level == "warning":
            colored_print("\n⚠️  此命令需要注意安全！", Colors.YELLOW if use_color else None)

        # Execute or display
        if dry_run:
            colored_print("\n🔍 干运行模式 - 未执行命令", Colors.CYAN if use_color else None)
            return True

        if confirm_action("\n是否执行此命令？", default=False):
            colored_print("⚡ 正在执行...", Colors.BLUE if use_color else None)
            execution_result = executor.execute_command(result["command"], query)

            # Display execution result
            if execution_result.success:
                colored_print("✅ 命令执行成功", Colors.GREEN if use_color else None)
                if execution_result.execution_time:
                    time_str = format_time(execution_result.execution_time)
                    colored_print(f"⏱️  执行时间: {time_str}", Colors.BLUE if use_color else None)
            else:
                colored_print("❌ 命令执行失败", Colors.RED if use_color else None)
                if execution_result.stderr:
                    colored_print(f"错误输出: {execution_result.stderr}", Colors.RED if use_color else None)
                if execution_result.return_code != -1:
                    colored_print(f"退出码: {execution_result.return_code}", Colors.RED if use_color else None)

            return execution_result.success
        else:
            colored_print("已取消执行", Colors.YELLOW if use_color else None)
            return False

    except KeyboardInterrupt:
        colored_print("\n操作已取消", Colors.YELLOW if use_color else None)
        return False
    except Exception as e:
        colored_print(f"发生错误: {e}", Colors.RED if use_color else None)
        return False


def interactive_mode(
    llm_client: SimpleLLMClient,
    executor: CommandExecutor,
    dry_run: bool = False,
    use_color: bool = True
) -> None:
    """Run interactive mode."""
    display_welcome()

    while True:
        try:
            # Get user input
            query = colored_input("> ", Colors.GREEN if use_color else None).strip()

            if not query:
                continue

            if query.lower() in ['quit', 'exit', 'q', '退出', '结束']:
                colored_print("👋 再见！", Colors.CYAN if use_color else None)
                break

            if query.lower() in ['help', 'h', '帮助']:
                print(format_help_text())
                continue

            if query.lower().startswith('--'):
                colored_print("交互模式下不支持命令行选项", Colors.YELLOW if use_color else None)
                continue

            # Handle the command
            handle_single_command(query, llm_client, executor, dry_run, use_color)

            print()  # Add spacing between commands

        except KeyboardInterrupt:
            colored_print("\n👋 再见！", Colors.CYAN if use_color else None)
            break
        except Exception as e:
            colored_print(f"发生错误: {e}", Colors.RED if use_color else None)
            continue


def main() -> None:
    """Main entry point."""
    # Parse arguments
    parser = create_parser()
    args = parser.parse_args()

    # Determine color usage
    use_color = not args.no_color and Colors.supports_color()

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
                with open(config_path, encoding='utf-8') as f:
                    import json
                    json.load(f)  # Custom config loading would go here

        config = config_manager.load_config()

        # Check API key
        if not config.llm.api_key:
            colored_print("❌ 错误: 未设置 OpenAI API Key", Colors.RED if use_color else None)
            colored_print("请设置环境变量: export OPENAI_API_KEY='your-api-key'", Colors.YELLOW if use_color else None)
            colored_print("或在配置文件中设置: ~/.config/nl2cmd/user.json", Colors.YELLOW if use_color else None)
            sys.exit(1)

        # Initialize components
        llm_client = SimpleLLMClient(config.llm)
        executor = CommandExecutor(config.safety)

        # Determine mode
        if args.interactive or not args.query:
            interactive_mode(llm_client, executor, args.dry_run, use_color)
        else:
            success = handle_single_command(
                args.query,
                llm_client,
                executor,
                args.dry_run,
                use_color
            )
            sys.exit(0 if success else 1)

    except KeyboardInterrupt:
        colored_print("\n操作已取消", Colors.YELLOW if use_color else None)
        sys.exit(0)
    except Exception as e:
        colored_print(f"程序发生错误: {e}", Colors.RED if use_color else None)
        if "--debug" in sys.argv:
            import traceback
            traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
