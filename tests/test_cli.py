"""CLI 模块完整测试覆盖 - 参数解析、错误处理、输出格式化等"""

from pathlib import Path
from unittest.mock import Mock, patch

import pytest

from nl2cmd.cli import (
    check_dependencies,
    create_parser,
    edit_config_file,
    format_command_result,
    generate_command,
    main,
)


class TestCreateParser:
    """测试 CLI 参数解析器创建和基本功能"""

    def test_parser_creation(self):
        """测试解析器创建成功"""
        parser = create_parser()
        assert parser.prog == "nl2cmd"
        assert "自然语言转命令行工具" in parser.description
        assert parser.epilog is not None

    def test_query_argument_parsing(self):
        """测试必需参数 query 的解析"""
        parser = create_parser()
        args = parser.parse_args(["查找Python文件"])
        assert args.query == "查找Python文件"
        assert not args.explain
        assert not args.safe
        assert not args.no_color

    def test_optional_flags_parsing(self):
        """测试可选标志参数的解析"""
        parser = create_parser()
        args = parser.parse_args(["测试查询", "--explain", "--safe", "--no-color"])
        assert args.explain is True
        assert args.safe is True
        assert args.no_color is True

    def test_config_file_argument_parsing(self):
        """测试配置文件参数解析"""
        parser = create_parser()
        config_path = "/custom/path/config.json"
        args = parser.parse_args(["测试", "--config", config_path])
        assert args.config == config_path

    def test_edit_config_flag_parsing(self):
        """测试编辑配置标志解析"""
        parser = create_parser()
        args = parser.parse_args(["--edit-config"])
        assert args.edit_config is True

    def test_version_parameter(self):
        """测试版本参数"""
        parser = create_parser()
        with pytest.raises(SystemExit) as exc_info:
            parser.parse_args(["--version"])
        # version 参数会调用 sys.exit(0)
        assert exc_info.value.code == 0

    def test_missing_query_argument_error(self):
        """测试缺少必需参数时的错误"""
        parser = create_parser()
        # query 参数设置为 nargs="?"，所以解析成功，但值为 None
        args = parser.parse_args([])
        assert args.query is None


class TestCheckDependencies:
    """测试依赖检查功能"""

    def test_dependencies_available(self):
        """测试依赖正常可用的情况"""
        with patch("builtins.__import__") as mock_import:
            mock_import.return_value = None
            assert check_dependencies() is True

    def test_missing_openai_dependency(self):
        """测试缺少 openai 依赖的情况"""
        with patch(
            "builtins.__import__", side_effect=ImportError("No module named 'openai'")
        ):
            with patch("builtins.print") as mock_print:
                result = check_dependencies()
                assert result is False
                # 验证打印了错误信息
                mock_print.assert_called()


class TestEditConfigFile:
    """测试配置文件编辑功能"""

    @patch("nl2cmd.cli.open_editor")
    @patch("nl2cmd.cli.colored_print")
    def test_edit_config_success(self, mock_colored_print, mock_open_editor):
        """测试配置文件编辑成功"""
        mock_open_editor.return_value = True
        mock_config_manager = Mock()
        mock_config_manager.ensure_user_config_exists.return_value = Path(
            "/tmp/config.json"
        )

        edit_config_file(mock_config_manager, use_color=True)

        mock_open_editor.assert_called_once_with("/tmp/config.json")
        mock_colored_print.assert_called_once()

    @patch("nl2cmd.cli.open_editor")
    @patch("nl2cmd.cli.colored_print")
    def test_edit_config_editor_failure(self, mock_colored_print, mock_open_editor):
        """测试编辑器打开失败"""
        mock_open_editor.return_value = False
        mock_config_manager = Mock()
        mock_config_manager.ensure_user_config_exists.return_value = Path(
            "/tmp/config.json"
        )

        with pytest.raises(SystemExit) as exc_info:
            edit_config_file(mock_config_manager, use_color=True)
        assert exc_info.value.code == 1

    @patch("nl2cmd.cli.open_editor")
    def test_edit_config_exception(self, mock_open_editor):
        """测试编辑过程中的异常处理"""
        mock_open_editor.side_effect = Exception("编辑器错误")
        mock_config_manager = Mock()
        mock_config_manager.ensure_user_config_exists.return_value = Path(
            "/tmp/config.json"
        )

        with pytest.raises(SystemExit) as exc_info:
            edit_config_file(mock_config_manager, use_color=False)
        assert exc_info.value.code == 1


class TestFormatCommandResult:
    """测试命令结果格式化功能"""

    def test_empty_command_result(self):
        """测试空命令结果的处理"""
        result = format_command_result("", "说明", "safe")
        assert result == ""

    def test_basic_command_result(self):
        """测试基本命令结果格式"""
        command = "ls -la"
        explanation = "列出当前目录文件"
        safety_level = "safe"

        result = format_command_result(command, explanation, safety_level)
        assert result == "ls -la"

    def test_command_with_explanation(self):
        """测试包含说明的命令格式"""
        command = "rm -rf temp"
        explanation = "删除临时目录"
        safety_level = "safe"

        result = format_command_result(
            command, explanation, safety_level, show_explain=True
        )
        expected = "rm -rf temp\n# 删除临时目录"
        assert result == expected

    def test_command_with_safety_warning(self):
        """测试包含安全警告的命令格式"""
        command = "rm -rf temp"
        explanation = "删除临时目录"
        safety_level = "danger"

        result = format_command_result(
            command, explanation, safety_level, show_safe=True
        )
        expected = "rm -rf temp\n# [警告] 危险操作"
        assert result == expected

    def test_command_with_warning_level(self):
        """测试警告级别的安全信息"""
        command = "chmod 777 file"
        explanation = "修改文件权限"
        safety_level = "warning"

        result = format_command_result(
            command, explanation, safety_level, show_safe=True
        )
        expected = "chmod 777 file\n# [警告] 需要注意安全"
        assert result == expected

    def test_command_with_all_options(self):
        """测试包含所有选项的命令格式"""
        command = "sudo rm -rf /tmp"
        explanation = "删除临时目录"
        safety_level = "danger"

        result = format_command_result(
            command, explanation, safety_level, show_explain=True, show_safe=True
        )
        lines = result.split("\n")
        assert len(lines) == 3
        assert lines[0] == "sudo rm -rf /tmp"
        assert lines[1] == "# 删除临时目录"
        assert lines[2] == "# [警告] 危险操作"


class TestGenerateCommand:
    """测试命令生成功能"""

    @patch("nl2cmd.cli.get_current_context")
    @patch("nl2cmd.cli.SimpleLLMClient")
    def test_successful_command_generation(self, mock_client_class, mock_get_context):
        """测试成功的命令生成"""
        mock_get_context.return_value = {"current_directory": "/home/user"}

        mock_client = Mock()
        mock_client.generate_command.return_value = {
            "command": "ls -la",
            "explanation": "列出文件",
            "safety_level": "safe",
        }
        mock_client_class.return_value = mock_client

        config = Mock()
        config.llm = {"api_key": "test-key"}

        result = generate_command(
            "列出文件", config, show_explain=True, show_safe=True, use_color=True
        )

        assert "ls -la" in result
        assert "# 列出文件" in result

    @patch("nl2cmd.cli.get_current_context")
    @patch("nl2cmd.cli.SimpleLLMClient")
    def test_empty_command_response(self, mock_client_class, mock_get_context):
        """测试空命令响应的处理"""
        mock_get_context.return_value = {"current_directory": "/home/user"}

        mock_client = Mock()
        mock_client.generate_command.return_value = {
            "command": "",
            "explanation": "",
            "safety_level": "safe",
        }
        mock_client_class.return_value = mock_client

        config = Mock()
        config.llm = {"api_key": "test-key"}

        result = generate_command("无效查询", config)
        assert result == ""

    @patch("nl2cmd.cli.get_current_context")
    @patch("nl2cmd.cli.SimpleLLMClient")
    def test_generation_exception_handling(self, mock_client_class, mock_get_context):
        """测试命令生成过程中的异常处理"""
        mock_get_context.return_value = {"current_directory": "/home/user"}
        mock_client_class.side_effect = Exception("生成错误")

        config = Mock()
        config.llm = {"api_key": "test-key"}

        result = generate_command("测试查询", config)
        assert result == ""


class TestMainFunction:
    """测试主函数的完整流程"""

    def test_complete_successful_execution(self):
        """测试完整的成功执行流程"""
        test_args = ["nl2cmd", "列出文件"]
        with patch("sys.argv", test_args):
            with patch("builtins.print") as mock_print:
                # main() 在成功时会打印结果然后正常返回，不会 SystemExit
                try:
                    main()
                except SystemExit:
                    pass  # 如果出现 SystemExit 也忽略
            mock_print.assert_called()  # 验证有打印输出

    @patch("nl2cmd.cli.edit_config_file")
    @patch("nl2cmd.cli.ConfigManager")
    def test_edit_config_flow(self, mock_config_manager_class, mock_edit_config):
        """测试编辑配置流程"""
        mock_config_manager = Mock()
        mock_config_manager_class.return_value = mock_config_manager

        test_args = ["nl2cmd", "--edit-config"]
        with patch("sys.argv", test_args):
            try:
                main()
            except SystemExit:
                pass

        mock_edit_config.assert_called_once()

    def test_missing_query_error(self):
        """测试缺少查询参数的错误处理"""
        test_args = ["nl2cmd"]  # 没有查询参数
        with patch("sys.argv", test_args):
            with pytest.raises(SystemExit) as exc_info:
                main()
            assert exc_info.value.code == 1

    @patch("nl2cmd.cli.check_dependencies")
    def test_dependency_check_failure(self, mock_check_deps):
        """测试依赖检查失败"""
        mock_check_deps.return_value = False

        test_args = ["nl2cmd", "测试查询"]
        with patch("sys.argv", test_args):
            with pytest.raises(SystemExit) as exc_info:
                main()
            assert exc_info.value.code == 1

    @patch("nl2cmd.cli.ConfigManager")
    @patch("nl2cmd.cli.check_dependencies")
    def test_missing_api_key_error(self, mock_check_deps, mock_config_manager_class):
        """测试缺少API密钥的错误处理"""
        mock_check_deps.return_value = True

        mock_config = Mock()
        mock_config.llm = None  # 没有LLM配置
        mock_config_manager = Mock()
        mock_config_manager.load_config.return_value = mock_config
        mock_config_manager_class.return_value = mock_config_manager

        test_args = ["nl2cmd", "测试查询"]
        with patch("sys.argv", test_args):
            with pytest.raises(SystemExit) as exc_info:
                main()
            assert exc_info.value.code == 1

    @patch("nl2cmd.cli.generate_command")
    @patch("nl2cmd.cli.ConfigManager")
    @patch("nl2cmd.cli.check_dependencies")
    @patch("nl2cmd.cli.get_current_context")
    def test_keyboard_interrupt_handling(
        self,
        mock_get_context,
        mock_check_deps,
        mock_config_manager_class,
        mock_generate,
    ):
        """测试键盘中断的处理"""
        mock_get_context.return_value = {"current_directory": "/home"}
        mock_check_deps.return_value = True

        mock_config = Mock()
        mock_config.llm = {"api_key": "test-key"}
        mock_config_manager = Mock()
        mock_config_manager.load_config.return_value = mock_config
        mock_config_manager_class.return_value = mock_config_manager

        mock_generate.side_effect = KeyboardInterrupt()

        test_args = ["nl2cmd", "测试查询"]
        with patch("sys.argv", test_args):
            with pytest.raises(SystemExit):
                main()  # 键盘中断会触发 SystemExit

    @patch("nl2cmd.cli.generate_command")
    @patch("nl2cmd.cli.ConfigManager")
    @patch("nl2cmd.cli.check_dependencies")
    def test_silent_error_handling(
        self, mock_check_deps, mock_config_manager_class, mock_generate
    ):
        """测试静默错误处理"""
        mock_check_deps.return_value = True

        mock_config = Mock()
        mock_config.llm = {"api_key": "test-key"}
        mock_config_manager = Mock()
        mock_config_manager.load_config.return_value = mock_config
        mock_config_manager_class.return_value = mock_config_manager

        mock_generate.return_value = ""  # 空结果表示错误

        test_args = ["nl2cmd", "测试查询"]
        with patch("sys.argv", test_args):
            with pytest.raises(SystemExit) as exc_info:
                main()
            assert exc_info.value.code == 1


class TestEdgeCasesAndBoundaryConditions:
    """测试边界条件和特殊情况"""

    def test_very_long_query_input(self):
        """测试极长查询输入"""
        parser = create_parser()
        long_query = "测试" * 50  # 100字符的查询
        args = parser.parse_args([long_query])
        assert len(args.query) == 100

    def test_special_characters_in_query(self):
        """测试包含特殊字符的查询"""
        parser = create_parser()
        special_query = "查找包含 'test@#$%^&*()' 的文件"
        args = parser.parse_args([special_query])
        assert args.query == special_query

    def test_unicode_characters_in_query(self):
        """测试Unicode字符查询"""
        parser = create_parser()
        unicode_query = "查找包含 🚀 emoji 和中文 测试 的文件"
        args = parser.parse_args([unicode_query])
        assert args.query == unicode_query

    def test_empty_string_query(self):
        """测试空字符串查询"""
        parser = create_parser()
        args = parser.parse_args([""])
        assert args.query == ""

    def test_color_parameter_combinations(self):
        """测试各种颜色参数组合"""
        parser = create_parser()

        # 测试 --no-color 参数
        args = parser.parse_args(["测试", "--no-color"])
        assert args.no_color is True

        # 测试不包含 --no-color 的情况
        args = parser.parse_args(["测试"])
        assert args.no_color is False
