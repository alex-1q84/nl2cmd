<!-- OPENSPEC:START -->
# OpenSpec Instructions

These instructions are for AI assistants working in this project.

Always open `@/openspec/AGENTS.md` when the request:
- Mentions planning or proposals (words like proposal, spec, change, plan)
- Introduces new capabilities, breaking changes, architecture shifts, or big performance/security work
- Sounds ambiguous and you need the authoritative spec before coding

Use `@/openspec/AGENTS.md` to learn:
- How to create and apply change proposals
- Spec format and conventions
- Project structure and guidelines

Keep this managed block so 'openspec update' can refresh the instructions.

<!-- OPENSPEC:END -->

# nl2cmd - 自然语言转命令行工具

> **变更记录 (Changelog)**
> - 2025-11-20 17:32:11: 完整重构项目文档，新增Mermaid架构图，更新模块索引和覆盖率统计
> - 2025-11-20 16:57:23: 初始化架构师文档，完整扫描项目结构并生成模块文档

## 项目愿景

nl2cmd 是一个专注的**纯命令生成器**，致力于将自然语言描述转换为准确的 shell 命令。项目秉持"做好一件事"的理念，提供极简、安全、高效的命令行转换体验。

## 架构总览

```mermaid
graph TD
    A["nl2cmd 项目根"] --> B["src/nl2cmd 核心模块"]
    A --> C["config 配置文件"]
    A --> D["项目配置文件"]

    B --> E["cli.py - CLI接口"]
    B --> F["core.py - 安全检查"]
    B --> G["config.py - 配置管理"]
    B --> H["llm_client.py - LLM客户端"]
    B --> I["utils.py - 工具函数"]
    B --> J["__main__.py - 模块入口"]
    B --> K["__init__.py - 模块初始化"]

    C --> L["default.json - 默认配置"]
    C --> M["user.json - 用户配置"]

    D --> N["pyproject.toml - 项目配置"]
    D --> O["README.md - 项目文档"]
    D --> P["main.py - 开发入口"]

    click B "./src/nl2cmd/CLAUDE.md" "查看核心模块文档"
    click C "./config/CLAUDE.md" "查看配置模块文档"
    click N "./pyproject.toml" "查看项目配置"
```

## 模块索引

| 模块路径 | 类型 | 职责描述 | 入口文件 | 文件数 | 测试覆盖 |
|---------|------|----------|----------|--------|----------|
| `src/nl2cmd` | 核心模块 | 自然语言命令转换的主要逻辑实现 | `cli.py` | 7 | 78% 覆盖率 |
| `config` | 配置模块 | 默认和用户配置文件管理 | `default.json` | 2 | 间接测试 |
| `tests` | 测试模块 | 完整的单元测试和集成测试套件 | `conftest.py` | 6 | 79个测试 |
| 项目根 | 配置层 | 项目构建和依赖管理 | `pyproject.toml` | 7 | N/A |

## 技术栈分析

### 语言分布
- **Python**: 100% (核心代码 + 配置文件)
- **JSON**: 配置文件格式
- **Markdown**: 文档格式

### 依赖管理
- **包管理**: uv (现代化Python包管理器)
- **核心依赖**: `openai>=1.0.0`, `httpx>=0.25.0`
- **开发依赖**: `pytest>=8.3.5`, `pytest-cov>=5.0.0`, `pytest-mock>=3.14.1`, `mypy>=1.14.1`
- **质量工具**: Ruff (代码检查/格式化)

## 运行与开发

### 快速启动
```bash
# 安装依赖
uv sync

# 开发安装
pip install -e .

# 设置API密钥
export NL2CMD_API_KEY="your-api-key-here"

# 运行示例
nl2cmd "查找当前目录所有Python文件"
```

### 开发工作流
```bash
# 代码格式化和检查
uv run ruff check src/
uv run ruff format src/

# 类型检查
uv run mypy src/

# 构建包
uv build

# 本地测试
python -m nl2cmd "创建名为test的目录" --explain
```

## 测试策略

**当前状态**: ✅ **完整测试覆盖已实现** (79个测试用例)

**实际测试结构**:
```
tests/
├── conftest.py              # pytest配置和fixture
├── test_config.py           # 配置管理测试
├── test_utils.py            # 工具函数测试
├── test_llm_client.py       # LLM客户端测试
├── test_safety_working.py   # 安全检查测试
└── test_integration.py      # 集成测试
```

**测试覆盖统计**:
- **总测试用例**: 79个
- **核心模块覆盖**: 78%
- **模块覆盖详情**:
  - `__init__.py`: 100% 覆盖
  - `core.py`: 100% 覆盖
  - `config.py`: 93% 覆盖
  - `llm_client.py`: 97% 覆盖
  - `utils.py`: 99% 覆盖
  - `cli.py`: 28% 覆盖 (主要是CLI入口逻辑)
  - `__main__.py`: 0% 覆盖 (模块入口)

**已实现的测试领域**:
- ✅ 危险命令检测逻辑的准确性
- ✅ 配置文件解析和验证机制
- ✅ LLM客户端错误处理和重试机制
- ✅ 工具函数和上下文检测
- ✅ 集成测试和端到端工作流
- ⚠️ CLI参数解析 (部分覆盖，需要更多测试)

## 项目开发指南

### 扩展指南
- 新增安全检查模式: 修改 `core.py` 和 `llm_client.py` 中的危险模式列表
- 支持新的LLM提供商: 扩展 `llm_client.py` 中的 `SimpleLLMClient` 类
- 增强上下文检测: 在 `utils.py` 的 `get_current_context()` 中添加新的环境检测
- 添加CLI选项: 在 `cli.py` 的 `create_parser()` 中扩展参数定义

### 性能优化建议
- 考虑添加API调用缓存机制
- 实现异步命令生成（高并发场景）
- 添加本地知识库支持，减少API依赖
