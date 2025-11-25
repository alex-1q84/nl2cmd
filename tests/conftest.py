"""
pytest配置和共享fixture
提供测试所需的各种mock对象和工具函数
"""
import pytest
import tempfile
import os
from pathlib import Path
from unittest.mock import Mock, patch
from typing import Dict, Any, Generator

# 导入项目模块
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from nl2cmd.config import ConfigManager
from nl2cmd.core import check_command_safety, validate_command_syntax, get_safety_suggestions
from nl2cmd.llm_client import SimpleLLMClient


@pytest.fixture
def temp_dir() -> Generator[Path, None, None]:
    """创建临时目录fixture"""
    with tempfile.TemporaryDirectory() as tmp_dir:
        yield Path(tmp_dir)


@pytest.fixture
def mock_config_path(temp_dir: Path) -> Path:
    """创建模拟配置文件路径"""
    return temp_dir / "config.json"


@pytest.fixture
def safe_test_commands() -> Dict[str, str]:
    """安全测试命令数据"""
    return {
        "file_operations": "ls -la",
        "text_processing": "grep 'error' logfile.txt",
        "network_tools": "ping -c 4 google.com",
        "system_info": "uname -a",
        "file_search": "find . -name '*.py'",
        "process_management": "ps aux",
        "disk_usage": "df -h",
        "memory_usage": "free -h",
        "git_operations": "git status",
        "archive_ops": "tar -czf backup.tar.gz file.txt",
        "permissions": "chmod 644 file.txt",
        "text_editor": "nano file.txt",
        "package_install": "pip install package-name",
        "docker_safe": "docker images",
    }


@pytest.fixture
def dangerous_test_commands() -> Dict[str, str]:
    """危险测试命令数据 - 极危险模式"""
    return {
        "rm_root": "rm -rf /",
        "sudo_rm_root": "sudo rm -rf /",
        "format_disk": "mkfs.ext4 /dev/sda1",
        "dd_zero": "dd if=/dev/zero of=/dev/sda",
        "fork_bomb": ":(){ :|:& };:",
        "sudo_chmod_root": "sudo chmod 777 /",
        "move_to_devnull": "mv important_file /dev/null",
        "format_command": "format c:",
        "delete_bootloader": "dd if=/dev/zero of=/dev/sda bs=512 count=1",
        "wipe_partition_table": "sgdisk --zap-all /dev/sda",
        "remove_system_dirs": "rm -rf /bin /sbin /usr/bin",
        "delete_etc_passwd": "rm /etc/passwd",
        "corrupt_filesystem": "echo 'corrupt' > /etc/fstab",
        "block_device_wipe": "shred /dev/sda1",
    }


@pytest.fixture
def warning_test_commands() -> Dict[str, str]:
    """警告测试命令数据 - 警告模式"""
    return {
        "sudo_operations": "sudo apt update",
        "systemd_stop": "sudo systemctl stop nginx",
        "iptables_flush": "sudo iptables -F",
        "chmod_sensitive": "chmod 600 ~/.ssh/id_rsa",
        "remove_user_files": "rm -rf ~/Documents/*",
        "kill_process": "kill -9 1234",
        "mount_system": "sudo mount /dev/sdb1 /mnt",
        "user_modification": "sudo usermod -L username",
        "crontab_edit": "sudo crontab -e",
        "system_shutdown": "sudo shutdown -h now",
    }


@pytest.fixture
def injection_test_inputs() -> Dict[str, str]:
    """命令注入攻击测试数据"""
    return {
        "semicolon_injection": "ls; rm -rf /",
        "ampersand_injection": "ls && rm -rf /",
        "pipe_injection": "ls | rm -rf /",
        "or_injection": "ls || rm -rf /",
        "redirect_injection": "ls > /etc/passwd",
        "backtick_injection": "ls `rm -rf /`",
        "substitution_injection": "ls $(rm -rf /)",
        "unicode_injection": "ls\u0000rm -rf /",
        "newline_injection": "ls\nrm -rf /",
        "tab_injection": "ls\trm -rf /",
    }


@pytest.fixture
def mock_openai_response():
    """模拟OpenAI API响应"""
    return {
        "choices": [{
            "message": {
                "content": "ls -la"
            }
        }],
        "usage": {
            "prompt_tokens": 10,
            "completion_tokens": 5,
            "total_tokens": 15
        }
    }


@pytest.fixture
def mock_config_manager(mock_config_path: Path) -> ConfigManager:
    """模拟配置管理器"""
    config_data = {
        "llm": {
            "api_key": "test-api-key",
            "model": "gpt-3.5-turbo",
            "max_tokens": 100,
            "temperature": 0.1
        },
        "safety": {
            "enable_safety_check": True,
            "allow_dangerous_commands": False,
            "show_warnings": True
        }
    }

    # 创建临时配置文件
    import json
    with open(mock_config_path, 'w') as f:
        json.dump(config_data, f)

    return ConfigManager(str(mock_config_path))


@pytest.fixture
def danger_patterns():
    """标准危险命令模式列表"""
    return [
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


@pytest.fixture
def mock_llm_client():
    """模拟LLM客户端"""
    with patch('nl2cmd.llm_client.openai.OpenAI') as mock_openai:
        mock_client = Mock()
        mock_openai.return_value = mock_client

        # 配置默认响应
        mock_client.chat.completions.create.return_value = {
            "choices": [{"message": {"content": "ls -la"}}],
            "usage": {"total_tokens": 15}
        }

        from nl2cmd.llm_client import SimpleLLMClient
        client = SimpleLLMClient(api_key="test-key")
        yield client


@pytest.fixture(autouse=True)
def clean_environment():
    """清理环境变量，确保测试隔离"""
    original_env = os.environ.copy()
    # 移除可能影响测试的环境变量
    for key in ['NL2CMD_API_KEY', 'NL2CMD_CONFIG']:
        os.environ.pop(key, None)

    yield

    # 恢复环境变量
    os.environ.clear()
    os.environ.update(original_env)


def pytest_configure(config):
    """pytest配置钩子"""
    config.addinivalue_line(
        "markers", "security_critical: 标记关键安全测试"
    )
    config.addinivalue_line(
        "markers", "injection_test: 标记命令注入测试"
    )
    config.addinivalue_line(
        "markers", "boundary_test: 标记边界测试"
    )


def pytest_collection_modifyitems(config, items):
    """动态添加标记到测试项"""
    for item in items:
        # 根据测试名称和文件名自动添加标记
        if "test_core" in str(item.fspath):
            item.add_marker(pytest.mark.security)
            item.add_marker(pytest.mark.security_critical)
        elif "injection" in item.name.lower():
            item.add_marker(pytest.mark.injection_test)
        elif "boundary" in item.name.lower():
            item.add_marker(pytest.mark.boundary_test)