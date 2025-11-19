# nl2cmd - 自然语言转命令行工具

一个简洁的自然语言转命令行工具，使用 OpenAI API 将自然语言描述转换为 shell 命令。

## ✨ 特性

- **纯命令生成器**: 默认只输出命令，专注做好一件事
- **极简依赖**: 仅依赖 `openai` 和 `httpx`
- **安全可靠**: 多层安全检查防止危险命令执行
- **智能上下文**: 自动检测当前目录、Git 状态等环境信息
- **配置编辑**: 支持 `--edit-config` 快速编辑配置文件

## 🚀 快速开始

### 方式一：安装包

```bash
# 使用 pip 安装
pip install nl2cmd

# 设置环境变量
export NL2CMD_API_KEY="your-api-key-here"

# 直接使用
nl2cmd "查找当前目录所有Python文件"
```

### 方式二：开发安装

```bash
# 克隆项目
git clone <repository-url> nl2cmd
cd nl2cmd

# 安装依赖
uv sync

# 开发安装
pip install -e .

# 设置环境变量
export NL2CMD_API_KEY="your-api-key-here"
```

## 📋 使用方法

### 基本用法

```bash
# 默认：只输出命令
nl2cmd "查找当前目录所有Python文件"

# 带解释的命令
nl2cmd "重启nginx服务" --explain

# 显示安全警告
nl2cmd "删除所有日志文件" --safe

# 编辑配置文件
nl2cmd --edit-config
```

### 命令行选项

```
usage: nl2cmd [-h] [--explain] [--safe] [--config CONFIG] [--no-color]
              [--edit-config] [--version]
              [query]

自然语言转命令行工具 - 纯命令生成器

positional arguments:
  query            自然语言描述的命令需求

options:
  -h, --help       显示此帮助信息
  --explain        显示命令说明
  --safe           显示安全警告（危险操作）
  --config CONFIG  指定配置文件路径
  --no-color       禁用彩色输出
  --edit-config    打开编辑器编辑用户配置文件
  --version        显示版本信息
```

## ⚙️ 配置

### 环境变量

```bash
export NL2CMD_API_KEY="your-api-key"        # 必需
export NL2CMD_BASE_URL="https://api.openai.com/v1"  # 可选
export NL2CMD_MODEL="gpt-4"                 # 可选
```

### 配置文件

用户配置文件位置：`~/.config/nl2cmd/user.json`

```json
{
  "llm": {
    "provider": "openai",
    "api_key": "${NL2CMD_API_KEY}",
    "base_url": "https://api.openai.com/v1",
    "model": "gpt-4",
    "timeout": 30
  },
  "safety": {
    "danger_commands": ["rm -rf", "sudo", "format", "fdisk"],
    "require_confirmation": true
  }
}
```

## 💡 使用示例

### 文件操作
```bash
# 输入: "查找所有大于10MB的文件"
nl2cmd "查找所有大于10MB的文件"
# 输出: find . -type f -size +10M -exec ls -lh {} \;

# 输入: "批量重命名.txt为.md"
nl2cmd "批量重命名.txt为.md" --explain
# 输出:
# for file in *.txt; do mv "$file" "${file%.txt}.md"; done
# # 将所有.txt文件重命名为.md文件
```

### Git 操作
```bash
# 输入: "提交所有修改，消息为修复bug"
nl2cmd "提交所有修改，消息为修复bug"
# 输出: git add . && git commit -m "修复bug"

# 输入: "查看最近的提交记录"
nl2cmd "查看最近的提交记录" --explain
# 输出:
# git log --oneline -10
# # 查看最近10条提交记录的简要信息
```

### 系统管理
```bash
# 输入: "检查端口80被哪个进程占用"
nl2cmd "检查端口80被哪个进程占用"
# 输出: lsof -i :80

# 输入: "删除所有日志文件"
nl2cmd "删除所有日志文件" --safe
# 输出:
# find . -name "*.log" -type f -delete
# # [警告] 危险操作
```

## 🔒 安全特性

### 危险命令检测
自动检测危险操作：
- 破坏性删除：`rm -rf /`
- 磁盘操作：`format`、`fdisk`
- 系统关机/重启：`shutdown`、`reboot`

### 安全机制
- 危险命令需要确认
- 支持安全模式预览命令效果
- 提供安全警告说明

## 🛠️ 开发

### 项目结构
```
nl2cmd/
├── pyproject.toml        # 项目配置
├── src/nl2cmd/           # 源代码
│   ├── __init__.py
│   ├── cli.py            # CLI接口
│   ├── config.py         # 配置管理
│   ├── core.py           # 核心功能
│   ├── llm_client.py     # LLM客户端
│   └── utils.py          # 工具函数
├── config/               # 配置文件
└── README.md
```

### 开发命令
```bash
# 代码检查
uv run ruff check src/
uv run ruff format src/

# 构建包
uv build

# 本地安装
pip install -e .
```

## 📝 许可证

MIT License

---

**提示**: 建议先使用 `--explain` 参数熟悉工具，再执行实际命令。