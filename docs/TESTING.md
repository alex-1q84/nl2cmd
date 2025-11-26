# nl2cmd 测试指南

## 概述

nl2cmd 项目使用 pytest 测试框架，建立完整的测试体系确保代码质量和安全检查逻辑的可靠性。

## 测试架构

### 测试类型

- 单元测试：测试各模块核心功能
- 安全测试：测试危险命令检测逻辑
- 集成测试：测试完整工作流
- 错误处理测试：测试异常情况处理

### 测试文件结构

```
tests/
├── conftest.py              # pytest配置
├── test_cli.py             # CLI接口测试 (33个测试)
├── test_safety_working.py  # 安全检查测试 (11个测试)
├── test_config.py          # 配置管理测试 (18个测试)
├── test_llm_client.py      # LLM客户端测试 (26个测试)
├── test_utils.py           # 工具函数测试 (22个测试)
└── test_integration.py     # 集成测试 (14个测试)
```

## 运行测试

### 运行测试

```bash
# 运行完整测试套件
./scripts/test.sh

# 运行所有测试
uv run pytest tests/

# 运行特定测试文件
uv run pytest tests/test_safety_working.py

# 详细输出
uv run pytest -v

# 显示覆盖率
uv run pytest --cov=src/nl2cmd --cov-report=term-missing
```

## 测试覆盖

### 当前状态

- 总测试数量：112个测试用例
- 代码覆盖率：92%
- 通过率：100%

### 模块覆盖率

| 模块 | 覆盖率 |
|------|--------|
| `core.py` | 100% |
| `llm_client.py` | 97% |
| `utils.py` | 99% |
| `config.py` | 93% |
| `cli.py` | 84% |
| `__init__.py` | 100% |
| `__main__.py` | 0% |

## 安全测试

### 危险命令检测

测试危险命令模式检测：

- 极危险模式：`rm -rf /`, `format`, `fdisk`
- 警告模式：`rm -rf`, `sudo`, `chmod 777`

## 编写测试

### 测试规范

- 测试类：`TestClassName`
- 测试方法：`test_specific_behavior`
- 测试文件：`test_module_name.py`

### Mock 使用

```python
from unittest.mock import patch, MagicMock

def test_api_call_with_mock(self):
    with patch('nl2cmd.llm_client.OpenAI') as mock_openai:
        mock_response = MagicMock()
        mock_response.choices[0].message.content = "命令: ls\n说明: 列出文件"
        mock_openai.return_value.chat.completions.create.return_value = mock_response

        result = client.generate_command("列出文件", {})
        assert result["command"] == "ls"
```

## 调试测试

```bash
# 详细输出
uv run pytest -v --tb=long

# 调试模式
uv run pytest --pdb

# 失败测试
uv run pytest --lf

# 覆盖率分析
uv run pytest --cov=src/nl2cmd --cov-report=html
```

## 最佳实践

1. 保持测试独立
2. 使用描述性命名
3. 测试边界情况
4. Mock外部依赖
5. 保持测试快速

## 性能

- 测试套件运行时间：~3秒
- 建议使用并行测试加速

---

*最后更新: 2025-11-26*