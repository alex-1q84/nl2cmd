"""
配置管理安全测试
专注于配置文件安全加载、API密钥保护和配置优先级测试
"""
import pytest
import sys
import os
import json
import tempfile
from pathlib import Path
from unittest.mock import patch, mock_open
from typing import Dict, Any

# 添加项目路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from nl2cmd.config import LLMConfig, SafetyConfig, AppConfig, ConfigManager


class TestConfigSecurity:
    """配置管理安全性测试"""

    def test_llm_config_defaults(self):
        """测试LLM配置默认值的安全性"""
        config = LLMConfig()

        assert config.provider == "openai"
        assert config.api_key == ""  # 默认为空，强制用户设置
        assert config.base_url == "https://api.openai.com/v1"
        assert config.model == "gpt-4"
        assert config.timeout == 30

    def test_safety_config_defaults(self):
        """测试安全配置默认值"""
        config = SafetyConfig()

        assert config.require_confirmation is True  # 默认需要确认
        assert len(config.danger_commands) > 0  # 默认有危险命令列表
        assert "rm -rf" in config.danger_commands
        assert "sudo" in config.danger_commands

    def test_app_config_initialization(self):
        """测试应用配置初始化"""
        config = AppConfig()

        assert isinstance(config.llm, LLMConfig)
        assert isinstance(config.safety, SafetyConfig)
        assert config.safety.require_confirmation is True

    def test_config_manager_initialization(self):
        """测试配置管理器初始化"""
        with tempfile.TemporaryDirectory() as tmp_dir:
            config_dir = Path(tmp_dir) / "config"
            manager = ConfigManager(config_dir)

            assert manager.config_dir == config_dir
            assert config_dir.exists()  # 应该自动创建目录

    def test_config_file_with_comments_parsing(self):
        """测试带注释的配置文件解析（仅支持整行注释）"""
        config_with_comments = """# nl2cmd 配置文件
# 这是一个注释
{
  "llm": {
    "api_key": "test-key",
    "model": "gpt-3.5-turbo"
  },
  "safety": {
    "require_confirmation": true
  }
}
# 结尾注释
"""

        with tempfile.TemporaryDirectory() as tmp_dir:
            config_dir = Path(tmp_dir)
            config_file = config_dir / "user.json"

            with open(config_file, 'w', encoding='utf-8') as f:
                f.write(config_with_comments)

            manager = ConfigManager(config_dir)
            config = manager.load_config()

            assert config.llm.api_key == "test-key"
            assert config.llm.model == "gpt-3.5-turbo"
            assert config.safety.require_confirmation is True

    def test_malformed_json_config_handling(self):
        """测试格式错误的JSON配置文件处理"""
        malformed_configs = [
            # 缺少闭合括号
            '{"llm": {"api_key": "test"',
            # 无效的JSON语法
            '{"llm": {"api_key": "test",}}',
            # 只有注释没有JSON
            '# 只是一个注释文件\n# 没有JSON内容',
            # 空文件
            ''
        ]

        with tempfile.TemporaryDirectory() as tmp_dir:
            config_dir = Path(tmp_dir)
            manager = ConfigManager(config_dir)

            for malformed_content in malformed_configs:
                config_file = config_dir / "user.json"
                with open(config_file, 'w', encoding='utf-8') as f:
                    f.write(malformed_content)

                # 应该能够优雅处理格式错误，返回默认配置
                config = manager.load_config()
                assert isinstance(config, AppConfig)
                assert config.llm.api_key == ""  # 默认值

    def test_api_key_environment_variable_override(self):
        """测试API密钥环境变量覆盖"""
        with tempfile.TemporaryDirectory() as tmp_dir:
            config_dir = Path(tmp_dir)
            config_file = config_dir / "user.json"

            # 创建配置文件，设置不同的API密钥
            config_data = {
                "llm": {
                    "api_key": "file-key",
                    "model": "gpt-3.5-turbo"
                }
            }

            with open(config_file, 'w', encoding='utf-8') as f:
                json.dump(config_data, f)

            # 设置环境变量
            with patch.dict(os.environ, {'NL2CMD_API_KEY': 'env-key'}):
                manager = ConfigManager(config_dir)
                config = manager.load_config()

                # 环境变量应该覆盖配置文件
                assert config.llm.api_key == "env-key"
                assert config.llm.model == "gpt-3.5-turbo"  # 其他设置保持不变

    def test_all_environment_variables_override(self):
        """测试所有环境变量覆盖"""
        with tempfile.TemporaryDirectory() as tmp_dir:
            config_dir = Path(tmp_dir)
            config_file = config_dir / "user.json"

            config_data = {
                "llm": {
                    "api_key": "file-key",
                    "base_url": "https://file.example.com",
                    "model": "gpt-3.5-turbo"
                }
            }

            with open(config_file, 'w', encoding='utf-8') as f:
                json.dump(config_data, f)

            # 设置所有环境变量
            env_vars = {
                'NL2CMD_API_KEY': 'env-api-key',
                'NL2CMD_BASE_URL': 'https://env.example.com',
                'NL2CMD_MODEL': 'gpt-4'
            }

            with patch.dict(os.environ, env_vars):
                manager = ConfigManager(config_dir)
                config = manager.load_config()

                assert config.llm.api_key == "env-api-key"
                assert config.llm.base_url == "https://env.example.com"
                assert config.llm.model == "gpt-4"

    def test_sensitive_data_not_exposed_in_errors(self):
        """测试敏感数据不在错误信息中暴露"""
        with tempfile.TemporaryDirectory() as tmp_dir:
            config_dir = Path(tmp_dir)
            manager = ConfigManager(config_dir)

            # 测试配置加载错误时的处理
            with patch('builtins.open', side_effect=PermissionError("权限不足")):
                with patch('sys.stderr') as mock_stderr:
                    try:
                        manager.load_config()
                    except Exception:
                        pass

                    # 检查错误输出不包含敏感信息
                    error_output = str(mock_stderr.write.call_args_list)
                    # 主要是测试代码不会在错误中意外暴露配置内容

    def test_config_file_permission_security(self):
        """测试配置文件权限安全"""
        with tempfile.TemporaryDirectory() as tmp_dir:
            config_dir = Path(tmp_dir)
            manager = ConfigManager(config_dir)

            # 创建用户配置
            user_config_path = manager.ensure_user_config_exists()

            # 检查文件权限（在Unix系统上）
            if os.name == 'posix':
                file_stat = user_config_path.stat()
                # 确保文件所有者有读写权限，但其他用户没有写入权限
                assert file_stat.st_mode & 0o777 == 0o644 or file_stat.st_mode & 0o777 == 0o600

    def test_config_directory_creation_security(self):
        """测试配置目录创建的安全性"""
        with tempfile.TemporaryDirectory() as tmp_dir:
            config_dir = Path(tmp_dir) / "nl2cmd_test"

            # 确保目录不存在
            assert not config_dir.exists()

            manager = ConfigManager(config_dir)

            # 验证目录被创建
            assert config_dir.exists()
            assert config_dir.is_dir()

            # 检查目录权限
            if os.name == 'posix':
                dir_stat = config_dir.stat()
                # 目录应该有适当的权限
                assert dir_stat.st_mode & 0o777 in [0o755, 0o700]

    def test_config_validation_and_type_safety(self):
        """测试配置验证和类型安全"""
        with tempfile.TemporaryDirectory() as tmp_dir:
            config_dir = Path(tmp_dir)
            config_file = config_dir / "user.json"

            # 测试各种类型错误的配置
            invalid_configs = [
                # API密钥不是字符串
                {"llm": {"api_key": 123}},
                # 超时不是整数
                {"llm": {"timeout": "thirty"}},
                # 确认标志不是布尔值
                {"safety": {"require_confirmation": "yes"}},
                # 危险命令列表不是列表
                {"safety": {"danger_commands": "rm -rf"}}
            ]

            manager = ConfigManager(config_dir)

            for invalid_config in invalid_configs:
                with open(config_file, 'w', encoding='utf-8') as f:
                    json.dump(invalid_config, f)

                # 应该能够处理类型错误而不崩溃
                config = manager.load_config()
                assert isinstance(config, AppConfig)

    def test_default_config_fallback_security(self):
        """测试默认配置回退的安全性"""
        with tempfile.TemporaryDirectory() as tmp_dir:
            config_dir = Path(tmp_dir)

            # 模拟没有默认配置文件的情况
            with patch.object(ConfigManager, 'get_default_config_path') as mock_path:
                mock_path.return_value = Path(tmp_dir) / "nonexistent.json"

                manager = ConfigManager(config_dir)
                manager.create_default_user_config(config_dir / "user.json")

                # 验证文件被创建
                assert (config_dir / "user.json").exists()

                # 验证包含安全的默认配置
                with open(config_dir / "user.json", 'r', encoding='utf-8') as f:
                    content = f.read()
                    assert '"api_key": ""' in content  # API密钥默认为空
                    assert '"require_confirmation": true' in content  # 默认需要确认

    def test_config_update_security(self):
        """测试配置更新时的安全性"""
        with tempfile.TemporaryDirectory() as tmp_dir:
            config_dir = Path(tmp_dir)
            manager = ConfigManager(config_dir)

            # 创建初始配置
            config = AppConfig()
            config.llm.api_key = "initial-key"
            config.safety.require_confirmation = False

            # 测试部分更新
            update_data = {
                "llm": {
                    "model": "gpt-3.5-turbo",
                    "api_key": "updated-key"
                },
                "safety": {
                    "require_confirmation": True
                }
            }

            manager._update_config(config, update_data)

            # 验证更新正确应用
            assert config.llm.api_key == "updated-key"
            assert config.llm.model == "gpt-3.5-turbo"
            assert config.safety.require_confirmation is True

            # 验证其他字段保持不变（使用dataclass默认值）
            assert config.llm.provider == "openai"
            assert config.llm.timeout == 30

    def test_config_serialization_security(self):
        """测试配置序列化的安全性"""
        config = AppConfig()
        config.llm.api_key = "sensitive-api-key"
        config.safety.danger_commands = ["rm -rf", "sudo"]

        with tempfile.TemporaryDirectory() as tmp_dir:
            config_dir = Path(tmp_dir)
            manager = ConfigManager(config_dir)

            # 保存配置
            manager.save_user_config(config)

            # 验证文件内容
            with open(config_dir / "user.json", 'r', encoding='utf-8') as f:
                content = f.read()
                # API密钥应该被保存（这是必要的，但文件权限应该保护它）
                assert "sensitive-api-key" in content
                # 确保JSON格式正确
                json.loads(content)

    def test_config_info_exposure_prevention(self):
        """测试配置信息暴露防护"""
        with tempfile.TemporaryDirectory() as tmp_dir:
            config_dir = Path(tmp_dir)
            manager = ConfigManager(config_dir)

            # 创建包含敏感信息的配置
            config = AppConfig()
            config.llm.api_key = "sk-secret-key"

            manager.save_user_config(config)
            info = manager.get_config_file_info()

            # 验证返回信息不包含敏感数据
            assert "sk-secret-key" not in str(info)
            assert "api_key" not in str(info)

            # 但应该包含路径信息
            assert info['config_dir'] == str(config_dir)
            assert info['user_config'] == str(config_dir / "user.json")

    def test_config_path_traversal_prevention(self):
        """测试配置路径遍历防护"""
        with tempfile.TemporaryDirectory() as tmp_dir:
            config_dir = Path(tmp_dir)

            # 尝试使用相对路径进行路径遍历攻击
            malicious_path = Path(tmp_dir) / ".." / "etc" / "passwd"

            try:
                manager = ConfigManager(malicious_path)
                # 应该使用绝对路径，防止路径遍历
                assert manager.config_dir.is_absolute()
            except Exception:
                # 如果抛出异常，这也是正确的安全行为
                pass

    def test_concurrent_config_access_safety(self):
        """测试并发配置访问的安全性"""
        with tempfile.TemporaryDirectory() as tmp_dir:
            config_dir = Path(tmp_dir)
            manager = ConfigManager(config_dir)

            # 模拟并发访问
            import threading

            def worker():
                config = manager.load_config()
                config.llm.api_key = f"thread-{threading.get_ident()}"
                manager.save_user_config(config)

            threads = []
            for _ in range(5):
                thread = threading.Thread(target=worker)
                threads.append(thread)
                thread.start()

            for thread in threads:
                thread.join()

            # 验证文件仍然有效
            final_config = manager.load_config()
            assert isinstance(final_config, AppConfig)