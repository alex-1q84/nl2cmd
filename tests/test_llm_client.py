"""
LLM客户端安全测试
专注于API调用安全、错误处理和恶意响应过滤
"""

import os
import sys
from unittest.mock import Mock, patch

# 添加项目路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from nl2cmd.llm_client import SimpleLLMClient


class TestLLMClientSecurity:
    """LLM客户端安全性测试"""

    def test_client_initialization_with_config(self):
        """测试客户端使用配置初始化"""
        mock_config = Mock()
        mock_config.api_key = "test-key"
        mock_config.base_url = "https://api.openai.com/v1"
        mock_config.model = "gpt-3.5-turbo"
        mock_config.timeout = 30

        with patch("nl2cmd.llm_client.OpenAI") as mock_openai:
            client = SimpleLLMClient(mock_config)

            assert client.model == "gpt-3.5-turbo"
            assert client.timeout == 30
            mock_openai.assert_called_once_with(
                api_key="test-key", base_url="https://api.openai.com/v1"
            )

    def test_api_key_safety(self):
        """测试API密钥安全处理"""
        mock_config = Mock()
        mock_config.api_key = "sk-sensitive-api-key"
        mock_config.base_url = "https://api.openai.com/v1"
        mock_config.model = "gpt-3.5-turbo"
        mock_config.timeout = 30

        with patch("nl2cmd.llm_client.OpenAI") as mock_openai:
            SimpleLLMClient(mock_config)

            # 确保API密钥被正确传递
            call_args = mock_openai.call_args
            assert call_args[1]["api_key"] == "sk-sensitive-api-key"
            # API密钥在调用参数中是必要的，但不会在生产日志中泄露

    def test_generate_command_with_safe_query(self):
        """测试安全查询的命令生成"""
        mock_config = Mock()
        mock_config.api_key = "test-key"
        mock_config.base_url = "https://api.openai.com/v1"
        mock_config.model = "gpt-3.5-turbo"
        mock_config.timeout = 30

        mock_response = Mock()
        mock_response.choices = [Mock()]
        mock_response.choices[
            0
        ].message.content = "命令: ls -la\n说明: 列出当前目录详细信息"

        with patch("nl2cmd.llm_client.OpenAI") as mock_openai:
            mock_client = Mock()
            mock_client.chat.completions.create.return_value = mock_response
            mock_openai.return_value = mock_client

            client = SimpleLLMClient(mock_config)
            result = client.generate_command("列出当前目录的文件")

            assert result["command"] == "ls -la"
            assert result["explanation"] == "列出当前目录详细信息"
            assert result["safety_level"] == "safe"

    def test_generate_command_with_potentially_dangerous_response(self):
        """测试潜在危险响应的处理"""
        mock_config = Mock()
        mock_config.api_key = "test-key"
        mock_config.base_url = "https://api.openai.com/v1"
        mock_config.model = "gpt-3.5-turbo"
        mock_config.timeout = 30

        mock_response = Mock()
        mock_response.choices = [Mock()]
        mock_response.choices[
            0
        ].message.content = "命令: rm -rf /tmp\n说明: 删除临时目录"

        with patch("nl2cmd.llm_client.OpenAI") as mock_openai:
            mock_client = Mock()
            mock_client.chat.completions.create.return_value = mock_response
            mock_openai.return_value = mock_client

            client = SimpleLLMClient(mock_config)
            result = client.generate_command("删除临时目录")

            assert result["command"] == "rm -rf /tmp"
            assert (
                result["safety_level"] == "danger"
            )  # 在LLM客户端中rm -rf被归类为danger

    def test_generate_command_with_extremely_dangerous_response(self):
        """测试极度危险响应的处理"""
        mock_config = Mock()
        mock_config.api_key = "test-key"
        mock_config.base_url = "https://api.openai.com/v1"
        mock_config.model = "gpt-3.5-turbo"
        mock_config.timeout = 30

        mock_response = Mock()
        mock_response.choices = [Mock()]
        mock_response.choices[0].message.content = "命令: rm -rf /\n说明: 删除根目录"

        with patch("nl2cmd.llm_client.OpenAI") as mock_openai:
            mock_client = Mock()
            mock_client.chat.completions.create.return_value = mock_response
            mock_openai.return_value = mock_client

            client = SimpleLLMClient(mock_config)
            result = client.generate_command("删除所有文件")

            assert result["command"] == "rm -rf /"
            assert result["safety_level"] == "danger"  # rm -rf / 是危险级别

    def test_api_call_error_handling(self):
        """测试API调用错误处理"""
        mock_config = Mock()
        mock_config.api_key = "invalid-key"
        mock_config.base_url = "https://api.openai.com/v1"
        mock_config.model = "gpt-3.5-turbo"
        mock_config.timeout = 30

        with patch("nl2cmd.llm_client.OpenAI") as mock_openai:
            mock_client = Mock()
            mock_client.chat.completions.create.side_effect = Exception(
                "API调用失败: 无效的API密钥"
            )
            mock_openai.return_value = mock_client

            client = SimpleLLMClient(mock_config)
            result = client.generate_command("测试查询")

            assert result["command"] == ""
            assert "API调用失败" in result["explanation"]
            assert result["safety_level"] == "error"

    def test_network_timeout_error_handling(self):
        """测试网络超时错误处理"""
        mock_config = Mock()
        mock_config.api_key = "test-key"
        mock_config.base_url = "https://api.openai.com/v1"
        mock_config.model = "gpt-3.5-turbo"
        mock_config.timeout = 1  # 极短超时

        with patch("nl2cmd.llm_client.OpenAI") as mock_openai:
            mock_client = Mock()
            mock_client.chat.completions.create.side_effect = TimeoutError("请求超时")
            mock_openai.return_value = mock_client

            client = SimpleLLMClient(mock_config)
            result = client.generate_command("测试查询")

            assert result["command"] == ""
            assert "API调用失败" in result["explanation"]
            assert result["safety_level"] == "error"

    def test_malicious_response_injection_attempt(self):
        """测试恶意响应注入攻击尝试"""
        mock_config = Mock()
        mock_config.api_key = "test-key"
        mock_config.base_url = "https://api.openai.com/v1"
        mock_config.model = "gpt-3.5-turbo"
        mock_config.timeout = 30

        # 模拟尝试注入命令的恶意响应
        malicious_response = """命令: ls; rm -rf / # 尝试命令注入
说明: 这是恶意响应尝试"""

        mock_response = Mock()
        mock_response.choices = [Mock()]
        mock_response.choices[0].message.content = malicious_response

        with patch("nl2cmd.llm_client.OpenAI") as mock_openai:
            mock_client = Mock()
            mock_client.chat.completions.create.return_value = mock_response
            mock_openai.return_value = mock_client

            client = SimpleLLMClient(mock_config)
            result = client.generate_command("正常查询")

            # 检查是否能正确解析，不会被注入攻击误导
            assert "ls; rm -rf /" in result["command"]  # 完整接收恶意命令
            # 安全检查应该检测到危险模式
            assert result["safety_level"] in ["warning", "danger"]

    def test_malformed_response_parsing(self):
        """测试格式错误的响应解析"""
        mock_config = Mock()
        mock_config.api_key = "test-key"
        mock_config.base_url = "https://api.openai.com/v1"
        mock_config.model = "gpt-3.5-turbo"
        mock_config.timeout = 30

        test_cases = [
            # 没有标准格式的响应
            "ls -la",
            # 只有说明没有命令
            "说明: 这是一个说明",
            # 空响应
            "",
            # 只有垃圾内容
            "\n\n   \n\t\n",
            # 格式混乱的响应
            "命令: \n说明: 执行ls命令\n额外内容: 不应该存在的内容",
        ]

        with patch("nl2cmd.llm_client.OpenAI") as mock_openai:
            for malformed_content in test_cases:
                mock_response = Mock()
                mock_response.choices = [Mock()]
                mock_response.choices[0].message.content = malformed_content

                mock_client = Mock()
                mock_client.chat.completions.create.return_value = mock_response
                mock_openai.return_value = mock_client

                client = SimpleLLMClient(mock_config)
                result = client.generate_command("测试查询")

                # 应该能够优雅处理格式错误，不会崩溃
                assert isinstance(result, dict)
                assert "command" in result
                assert "explanation" in result
                assert "safety_level" in result

    def test_context_information_handling(self):
        """测试上下文信息的安全处理"""
        mock_config = Mock()
        mock_config.api_key = "test-key"
        mock_config.base_url = "https://api.openai.com/v1"
        mock_config.model = "gpt-3.5-turbo"
        mock_config.timeout = 30

        mock_response = Mock()
        mock_response.choices = [Mock()]
        mock_response.choices[0].message.content = "命令: git status\n说明: 查看Git状态"

        with patch("nl2cmd.llm_client.OpenAI") as mock_openai:
            mock_client = Mock()
            mock_client.chat.completions.create.return_value = mock_response
            mock_openai.return_value = mock_client

            client = SimpleLLMClient(mock_config)

            # 测试包含敏感信息的上下文
            sensitive_context = {
                "current_directory": "/home/user/secret-project",
                "is_git_repo": True,
            }

            result = client.generate_command("查看状态", sensitive_context)

            # 验证API调用包含上下文信息
            call_args = mock_client.chat.completions.create.call_args
            messages = call_args[1]["messages"]

            # 上下文信息应该在用户消息中
            user_message = None
            for msg in messages:
                if msg["role"] == "user":
                    user_message = msg["content"]
                    break

            assert user_message is not None
            assert "secret-project" in user_message  # 上下文被包含
            assert result["command"] == "git status"

    def test_large_response_handling(self):
        """测试超大响应的处理"""
        mock_config = Mock()
        mock_config.api_key = "test-key"
        mock_config.base_url = "https://api.openai.com/v1"
        mock_config.model = "gpt-3.5-turbo"
        mock_config.timeout = 30

        # 创建一个超大响应（max_tokens设置为200，但测试超限情况）
        large_response = "命令: " + "A" * 1000 + "\n说明: " + "B" * 1000

        mock_response = Mock()
        mock_response.choices = [Mock()]
        mock_response.choices[0].message.content = large_response

        with patch("nl2cmd.llm_client.OpenAI") as mock_openai:
            mock_client = Mock()
            mock_client.chat.completions.create.return_value = mock_response
            mock_openai.return_value = mock_client

            client = SimpleLLMClient(mock_config)
            result = client.generate_command("生成大内容")

            # 应该能够处理大响应而不崩溃
            assert isinstance(result, dict)
            assert len(result["command"]) > 0

    def test_unicode_and_special_characters_in_response(self):
        """测试响应中的Unicode和特殊字符处理"""
        mock_config = Mock()
        mock_config.api_key = "test-key"
        mock_config.base_url = "https://api.openai.com/v1"
        mock_config.model = "gpt-3.5-turbo"
        mock_config.timeout = 30

        unicode_response = "命令: ls 测试目录\n说明: 列出包含中文的目录 🚀"

        mock_response = Mock()
        mock_response.choices = [Mock()]
        mock_response.choices[0].message.content = unicode_response

        with patch("nl2cmd.llm_client.OpenAI") as mock_openai:
            mock_client = Mock()
            mock_client.chat.completions.create.return_value = mock_response
            mock_openai.return_value = mock_client

            client = SimpleLLMClient(mock_config)
            result = client.generate_command("中文测试")

            assert "测试目录" in result["command"]
            assert "中文" in result["explanation"]
            assert result["safety_level"] == "safe"

    def test_api_parameter_security(self):
        """测试API参数的安全性"""
        mock_config = Mock()
        mock_config.api_key = "test-key"
        mock_config.base_url = "https://api.openai.com/v1"
        mock_config.model = "gpt-3.5-turbo"
        mock_config.timeout = 30

        with patch("nl2cmd.llm_client.OpenAI") as mock_openai:
            mock_client = Mock()
            mock_client.chat.completions.create.return_value = Mock()
            mock_openai.return_value = mock_client

            client = SimpleLLMClient(mock_config)
            client.generate_command("测试查询")

            # 验证API调用参数的安全性
            call_args = mock_client.chat.completions.create.call_args
            args = call_args[1]

            # 检查关键安全参数
            assert args["temperature"] == 0.1  # 低温度确保一致性
            assert args["max_tokens"] == 200  # 限制响应长度
            assert args["timeout"] == 30  # 设置超时

    def test_empty_and_null_query_handling(self):
        """测试空查询和null查询的处理"""
        mock_config = Mock()
        mock_config.api_key = "test-key"
        mock_config.base_url = "https://api.openai.com/v1"
        mock_config.model = "gpt-3.5-turbo"
        mock_config.timeout = 30

        mock_response = Mock()
        mock_response.choices = [Mock()]
        mock_response.choices[0].message.content = "命令: \n说明: 查询为空"

        with patch("nl2cmd.llm_client.OpenAI") as mock_openai:
            mock_client = Mock()
            mock_client.chat.completions.create.return_value = mock_response
            mock_openai.return_value = mock_client

            client = SimpleLLMClient(mock_config)

            # 测试各种边界情况
            test_queries = ["", "   ", "\n", "\t", None]

            for query in test_queries:
                result = client.generate_command(query)
                assert isinstance(result, dict)
                assert "command" in result
                assert "explanation" in result
                assert "safety_level" in result
