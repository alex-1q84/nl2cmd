# nl2cmd 测试指南

## 概述

nl2cmd 项目采用 pytest 作为主要测试框架，建立了完整的测试体系来确保代码质量、安全检查逻辑的可靠性以及用户体验的一致性。

## 测试架构

### 测试类型

1. **单元测试**: 测试各个模块的核心功能
2. **安全测试**: 专门测试危险命令检测和安全检查逻辑
3. **集成测试**: 测试完整的端到端工作流
4. **错误处理测试**: 测试各种异常情况的处理

### 测试文件结构

```
tests/
├── conftest.py                    # pytest 配置和通用 fixture
├── test_safety_working.py        # 安全检查专项测试 (11个测试)
├── test_config.py                # 配置管理测试 (18个测试)
├── test_llm_client.py            # LLM 客户端测试 (17个测试)
├── test_utils.py                 # 工具函数测试 (20个测试)
└── test_integration.py           # 集成测试 (14个测试)
```

## 运行测试

### 快速运行

```bash
# 运行完整测试套件
./scripts/test.sh

# 或者使用 uv 直接运行
uv run scripts/test.sh
```

### 单独运行测试

```bash
# 运行所有测试
uv run pytest tests/

# 运行特定测试文件
uv run pytest tests/test_safety_working.py

# 运行特定测试类
uv run pytest tests/test_integration.py::TestEndToEndWorkflow

# 运行特定测试方法
uv run pytest tests/test_safety_working.py::TestWorkingSafetyFunctions::test_dangerous_commands_are_detected
```

### 测试选项

```bash
# 详细输出
uv run pytest -v

# 显示覆盖率
uv run pytest --cov=src/nl2cmd --cov-report=term-missing

# 生成HTML覆盖率报告
uv run pytest --cov=src/nl2cmd --cov-report=html

# 并行运行（需要安装 pytest-xdist）
uv run pytest -n auto
```

## 测试覆盖

### 当前状态

- **总测试数量**: 80个测试用例
- **代码覆盖率**: 70.35%
- **通过率**: 100%

### 模块覆盖率

| 模块 | 覆盖率 | 测试文件 |
|------|--------|----------|
| `core.py` | 100% | `test_safety_working.py` |
| `llm_client.py` | 97% | `test_llm_client.py` |
| `utils.py` | 99% | `test_utils.py` |
| `config.py` | 93% | `test_config.py` |
| `cli.py` | 0% | `test_integration.py` |

## 安全测试重点

### 危险命令检测

安全测试重点关注以下危险命令模式的检测：

- **极危险模式**: `rm -rf /`, `format`, `fdisk` 等
- **警告模式**: `rm -rf`, `sudo`, `chmod 777` 等

### 测试用例

```python
def test_dangerous_commands_are_detected(self):
    """测试危险命令被正确检测"""
    dangerous_commands = [
        "rm -rf /",
        "sudo rm -rf /home",
        "format /dev/sda1",
        "dd if=/dev/zero of=/dev/sda"
    ]

    for cmd in dangerous_commands:
        result = check_command_safety(cmd)
        assert result == "danger"
```

## 编写新测试

### 测试命名规范

- 测试类: `TestClassName` (PascalCase)
- 测试方法: `test_specific_behavior` (snake_case)
- 测试文件: `test_module_name.py`

### 测试结构

```python
class TestModuleName:
    """模块名称测试"""

    def setup_method(self):
        """每个测试方法前的设置"""
        pass

    def test_specific_functionality(self):
        """测试特定功能"""
        # Arrange - 准备测试数据
        # Act - 执行被测试的操作
        # Assert - 验证结果
        assert expected_result == actual_result
```

### Mock 使用

```python
from unittest.mock import patch, MagicMock

def test_api_call_with_mock(self):
    """测试API调用（使用Mock）"""
    with patch('nl2cmd.llm_client.OpenAI') as mock_openai:
        # 设置Mock行为
        mock_response = MagicMock()
        mock_response.choices = [MagicMock()]
        mock_response.choices[0].message.content = "命令: ls\n说明: 列出文件"
        mock_openai.return_value.chat.completions.create.return_value = mock_response

        # 执行测试
        result = client.generate_command("列出文件", {})

        # 验证结果
        assert result["command"] == "ls"
```

## 持续集成

测试脚本包含完整的CI/CD支持：

```bash
#!/bin/bash
# CI/CD 测试管道
set -e

# 运行安全测试
uv run pytest tests/test_safety_working.py -v

# 运行所有测试并生成覆盖率报告
uv run pytest tests/ --cov=src/nl2cmd --cov-report=html

# 运行代码质量检查
uv run ruff check src/ tests/

# 运行类型检查
uv run mypy src/
```

## 调试测试

### 失败测试调试

```bash
# 详细显示失败信息
uv run pytest -v --tb=long

# 进入调试模式
uv run pytest --pdb

# 只运行失败的测试
uv run pytest --lf

# 显示最慢的10个测试
uv run pytest --durations=10
```

### 测试覆盖率分析

```bash
# 生成详细的覆盖率报告
uv run pytest --cov=src/nl2cmd --cov-report=html --cov-report=term

# 查看覆盖率报告
open htmlcov/index.html
```

## 最佳实践

1. **保持测试独立**: 每个测试应该独立运行，不依赖其他测试
2. **使用描述性命名**: 测试名称应该清楚描述测试的内容
3. **测试边界情况**: 不仅测试正常情况，也要测试边界和异常情况
4. **Mock外部依赖**: 使用Mock避免真实的网络调用和文件操作
5. **保持测试快速**: 使用合理的Mock策略，避免不必要的延迟
6. **定期运行**: 在每次代码变更后运行相关测试

## 性能考虑

- 测试套件完整运行时间: ~2秒
- 安全测试: ~0.02秒
- 集成测试: ~0.16秒
- 建议使用并行测试来加速大型测试套件

## 故障排除

### 常见问题

1. **导入错误**: 确保在测试开始时添加了正确的项目路径
2. **Mock不生效**: 检查Mock的路径是否正确
3. **测试环境差异**: 使用fixture确保测试环境的一致性
4. **覆盖率不足**: 检查是否遗漏了某些代码路径

### 获取帮助

```bash
# 查看 pytest 帮助
uv run pytest --help

# 查看特定配置
uv run pytest --ini-file
```

---

*最后更新: 2025-11-25*