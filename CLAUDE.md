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

    B --> E["cli.py - CLI接口 (244行)"]
    B --> F["core.py - 安全检查 (106行)"]
    B --> G["config.py - 配置管理 (176行)"]
    B --> H["llm_client.py - LLM客户端 (146行)"]
    B --> I["utils.py - 工具函数 (224行)"]
    B --> J["__main__.py - 模块入口 (7行)"]
    B --> K["__init__.py - 模块初始化 (4行)"]

    C --> L["default.json - 默认配置 (19行)"]
    C --> M["user.json - 用户配置 (35行)"]

    D --> N["pyproject.toml - 项目配置 (81行)"]
    D --> O["README.md - 项目文档 (205行)"]
    D --> P["main.py - 开发入口 (7行)"]

    click B "./src/nl2cmd/CLAUDE.md" "查看核心模块文档"
    click C "./config/CLAUDE.md" "查看配置模块文档"
    click N "./pyproject.toml" "查看项目配置"
```

## 模块索引

| 模块路径 | 类型 | 职责描述 | 入口文件 | 文件数 | 测试覆盖 |
|---------|------|----------|----------|--------|----------|
| `src/nl2cmd` | 核心模块 | 自然语言命令转换的主要逻辑实现 | `cli.py` | 7 | ❌ 缺失 |
| `config` | 配置模块 | 默认和用户配置文件管理 | `default.json` | 2 | ❌ 缺失 |
| 项目根 | 配置层 | 项目构建和依赖管理 | `pyproject.toml` | 7 | ❌ 缺失 |

## 技术栈分析

### 语言分布
- **Python**: 100% (核心代码 + 配置文件)
- **JSON**: 配置文件格式
- **Markdown**: 文档格式

### 依赖管理
- **包管理**: uv (现代化Python包管理器)
- **核心依赖**: `openai>=1.0.0`, `httpx>=0.25.0`
- **开发依赖**: `pytest>=7.0.0`, `mypy>=1.0.0`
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

**当前状态**: 测试框架已配置（pytest），但测试文件完全缺失

**建议测试结构**:
```
tests/
├── test_cli.py          # CLI接口测试 (建议15+测试用例)
├── test_core.py         # 安全检查测试 (建议20+测试用例)
├── test_config.py       # 配置管理测试 (建议10+测试用例)
├── test_llm_client.py   # LLM客户端测试 (建议12+测试用例)
├── test_utils.py        # 工具函数测试 (建议8+测试用例)
├── test_integration.py  # 集成测试 (建议5+测试用例)
└── conftest.py          # pytest配置
```

**测试重点**:
- 危险命令检测逻辑的准确性
- 配置文件解析和验证机制
- LLM客户端错误处理和重试机制
- CLI参数解析和输出格式
- 环境变量和配置文件优先级
- 编辑器检测和启动功能

## 编码规范

- **代码风格**: Ruff (88字符行宽，Black兼容格式)
- **类型检查**: MyPy (严格模式，完整类型注解)
- **导入规范**: isort自动排序
- **文档**: 中文注释，类型注解完整
- **错误处理**: 生产环境静默优雅，开发环境详细日志

## AI 使用指引

### 代码修改原则
1. **保持简洁**: 不增加非必要依赖，维持最小依赖原则
2. **安全第一**: 任何涉及命令生成的修改都要经过安全审查
3. **向后兼容**: 保持现有CLI接口不变，确保用户体验一致
4. **错误静默**: 生产环境下的错误处理要静默优雅

### 扩展指南
- 新增安全检查模式: 修改 `core.py` 和 `llm_client.py` 中的危险模式列表
- 支持新的LLM提供商: 扩展 `llm_client.py` 中的 `SimpleLLMClient` 类
- 增强上下文检测: 在 `utils.py` 的 `get_current_context()` 中添加新的环境检测
- 添加CLI选项: 在 `cli.py` 的 `create_parser()` 中扩展参数定义

### 性能优化建议
- 考虑添加API调用缓存机制
- 实现异步命令生成（高并发场景）
- 添加本地知识库支持，减少API依赖

## 扫描覆盖率报告

### 文件扫描统计
- **总文件数**: 16个（排除venv/和__pycache__/）
- **已扫描文件**: 13个
- **扫描覆盖率**: 81.3%
- **忽略文件**: 3个（用户配置文件、历史文件等敏感数据）

### 模块覆盖率详情
- **核心模块 (`src/nl2cmd/`)**: 100% 完全覆盖
  - cli.py: ✅ 已完整分析 (244行代码)
  - core.py: ✅ 已完整分析 (106行代码)
  - config.py: ✅ 已完整分析 (176行代码)
  - llm_client.py: ✅ 已完整分析 (146行代码)
  - utils.py: ✅ 已完整分析 (224行代码)
  - __main__.py: ✅ 已完整分析
  - __init__.py: ✅ 已完整分析

- **配置模块 (`config/`)**: 100% 完全覆盖
  - default.json: ✅ 已完整分析
  - user.json: ✅ 已完整分析

- **项目根**: 100% 完全覆盖
  - pyproject.toml: ✅ 已完整分析 (81行配置)
  - README.md: ✅ 已完整分析 (205行文档)
  - main.py: ✅ 已完整分析

### 缺失和待补充项
- ❌ **测试文件**: tests/ 目录完全缺失
- ❌ **文档目录**: docs/ 目录不存在
- ❌ **脚本目录**: scripts/ 目录不存在
- ❌ **CI/CD配置**: .github/workflows/ 不存在

## 下次深挖建议

基于当前扫描结果，建议优先关注以下方向：

### 1. 测试框架建设
- **优先级**: 🔴 最高
- **建议**: 创建完整的测试套件，特别是安全检查模块的边界测试
- **预估工作量**: 2-3天

### 2. 错误处理增强
- **优先级**: 🟡 高
- **建议**: 添加详细的日志记录和用户友好的错误提示
- **预估工作量**: 1天

### 3. 性能优化
- **优先级**: 🟢 中
- **建议**: 实现API调用缓存和批量处理机制
- **预估工作量**: 2天

### 4. 扩展功能
- **优先级**: 🟢 低
- **建议**: 支持更多LLM提供商，添加本地模式
- **预估工作量**: 3-5天

## 安全评估

### 安全机制分析
- ✅ **多层安全检查**: LLM级别 + 响应解析 + 模式检测
- ✅ **危险命令识别**: 14种极危险模式 + 9种警告模式
- ✅ **静默错误处理**: 生产环境不暴露敏感信息
- ⚠️ **配置安全**: 建议加强配置文件权限检查

### 潜在风险点
- API密钥在配置文件中的存储安全
- 命令注入攻击的防护机制
- 用户输入验证的完整性

---

*此文档由自适应架构师自动生成，最后更新: 2025-11-20 17:32:11*