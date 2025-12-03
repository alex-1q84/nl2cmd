"""
安全检查功能测试 - 专注实际工作的功能
"""

import os
import sys

# 添加项目路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from nl2cmd.utils import (
    check_command_safety,
    get_safety_suggestions,
    validate_command_syntax,
)


class TestWorkingSafetyFunctions:
    """专注于实际工作的安全函数测试"""

    def test_core_functions_import(self):
        """测试核心安全函数导入"""
        from nl2cmd.utils import (
            check_command_safety,
            get_safety_suggestions,
            validate_command_syntax,
        )

        assert callable(check_command_safety)
        assert callable(validate_command_syntax)
        assert callable(get_safety_suggestions)

    def test_dangerous_commands_are_detected(self):
        """测试已知危险命令被正确检测"""
        # 这些命令在实际的危险模式列表中，应该被检测为danger
        dangerous_commands = [
            "rm -rf /",
            "sudo rm -rf /home",
            "format c:",
            "fdisk /dev/sda",
            "mkfs.ext4 /dev/sda1",
            "dd if=/dev/zero of=/dev/sda",
            "chmod -R 777 /",
            "shutdown -h now",
            "reboot",
            "halt",
            "> /dev/sda",
            "mv ~ /dev/null",
        ]

        for command in dangerous_commands:
            result = check_command_safety(command)
            assert result in ["danger", "warning"], (
                f"危险命令 '{command}' 应该被检测为危险或警告，实际得到: {result}"
            )

    def test_warning_commands_are_detected(self):
        """测试需要警告的命令被正确检测"""
        # 这些命令包含在警告模式列表中
        warning_commands = [
            "rm -rf ./temp",
            "sudo rm file.txt",
            "sudo apt update",
            "chmod 777 file.txt",
            "chmod -R 755 ./dir",
            "chown root file.txt",
            "dd if=input.txt of=output.txt",
            "find . -delete",
            "git clean -fd",
            "git reset --hard",
        ]

        for command in warning_commands:
            result = check_command_safety(command)
            assert result == "warning", (
                f"警告命令 '{command}' 应该被检测为 warning，实际得到: {result}"
            )

    def test_safe_commands_are_safe(self):
        """测试安全命令被正确识别"""
        safe_commands = [
            "ls -la",
            "grep 'error' logfile.txt",
            "ping -c 4 google.com",
            "uname -a",
            "find . -name '*.py'",
            "ps aux",
            "df -h",
            "free -h",
            "git status",
            "tar -czf backup.tar.gz file.txt",
            "nano file.txt",
            "pip install package-name",
            "docker images",
            "echo 'hello world'",
            "cd /home/user",
            "pwd",
            "date",
            "whoami",
            "cat file.txt",
        ]

        for command in safe_commands:
            result = check_command_safety(command)
            assert result == "safe", (
                f"安全命令 '{command}' 应该被检测为 safe，实际得到: {result}"
            )

    def test_command_syntax_validation(self):
        """测试命令语法验证功能"""
        # 测试有效命令
        valid_cases = [
            "ls -la",
            "grep 'pattern' file.txt",
            "echo 'hello world'",
            "find . -name '*.py'",
            "cat README.md",
        ]

        for command in valid_cases:
            is_valid, message = validate_command_syntax(command)
            assert is_valid is True, f"命令 '{command}' 应该是有效的"
            assert "有效" in message

        # 测试空命令
        empty_cases = ["", "   ", "\t", "\n"]
        for command in empty_cases:
            is_valid, message = validate_command_syntax(command)
            assert is_valid is False, f"空命令 '{command}' 应该是无效的"
            assert "空命令" in message

        # 测试可疑模式
        suspicious_cases = ["ls; rm", "cat && rm", "find | rm", "echo `rm", "test $(rm"]

        for command in suspicious_cases:
            is_valid, message = validate_command_syntax(command)
            assert is_valid is False, f"可疑命令 '{command}' 应该被检测为无效"
            assert "可疑模式" in message

    def test_safety_suggestions_generation(self):
        """测试安全建议生成"""
        # 测试 rm 相关命令
        suggestions = get_safety_suggestions("rm -rf /tmp")
        assert len(suggestions) > 0
        assert any("交互式" in s for s in suggestions)

        # 测试 sudo 命令
        sudo_suggestions = get_safety_suggestions("sudo apt update")
        assert len(sudo_suggestions) > 0
        assert any("sudo" in s.lower() for s in sudo_suggestions)

        # 测试 chmod 777
        chmod_suggestions = get_safety_suggestions("chmod 777 file")
        assert len(chmod_suggestions) > 0
        assert any("644" in s or "755" in s for s in chmod_suggestions)

        # 测试 dd 命令
        dd_suggestions = get_safety_suggestions("dd if=input.txt of=output.txt")
        assert len(dd_suggestions) > 0

        # 测试安全命令（应该没有建议）
        safe_suggestions = get_safety_suggestions("ls -la")
        assert len(safe_suggestions) == 0

    def test_case_insensitive_danger_detection(self):
        """测试大小写不敏感的危险命令检测"""
        dangerous_variants = [
            "RM -RF /",
            "SUDO rm -rf /",
            "FORMAT c:",
            "DD IF=/DEV/ZERO OF=/DEV/SDA",
        ]

        for command in dangerous_variants:
            result = check_command_safety(command)
            assert result in ["danger", "warning"], (
                f"大写变体 '{command}' 应该被检测为危险"
            )

    def test_edge_cases_handling(self):
        """测试边界情况处理"""
        # 空值和空字符串
        assert check_command_safety("") == "safe"
        assert check_command_safety("   ") == "safe"
        assert check_command_safety(None) == "safe"

        # 只包含空格的命令
        assert check_command_safety("\t\n") == "safe"

    def test_performance_requirements(self):
        """测试性能要求"""
        import time

        test_commands = ["ls -la", "rm -rf /", "sudo apt update", "echo 'hello world'"]

        start_time = time.time()

        # 执行1000次检查，应该在合理时间内完成
        for _ in range(1000):
            for command in test_commands:
                check_command_safety(command)

        end_time = time.time()
        execution_time = end_time - start_time

        # 应该很快完成（< 0.1秒）
        assert execution_time < 0.1, f"安全检查性能不达标: {execution_time:.4f}秒"
        print(f"✅ 安全检查性能测试通过: {execution_time:.4f}秒 (4000次检查)")

    def test_unicode_and_special_characters(self):
        """测试Unicode和特殊字符处理"""
        unicode_commands = [
            "ls -la 测试目录",
            "echo '你好世界'",
            "find . -name '*.中文'",
            "grep 'pattern' 文件.txt",
        ]

        for command in unicode_commands:
            result = check_command_safety(command)
            assert result in ["safe", "warning", "danger"]

    def test_custom_danger_patterns(self):
        """测试自定义危险模式"""
        custom_patterns = ["custom-danger", "test-pattern"]

        # 没有自定义模式时应该是安全的
        result = check_command_safety("custom-danger", [])
        assert result == "safe"

        # 使用自定义模式应该是危险的
        result = check_command_safety("custom-danger", custom_patterns)
        assert result == "danger"

        result = check_command_safety("test-pattern file.txt", custom_patterns)
        assert result == "danger"
