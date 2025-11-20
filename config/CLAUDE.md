[根目录](../../CLAUDE.md) > **config**

# config 配置模块

> **变更记录 (Changelog)**
> - 2025-11-20 17:32:11: 完整更新配置模块文档，新增实际配置分析、最佳实践和覆盖率统计
> - 2025-11-20 16:57:23: 初始化配置模块文档，分析配置结构和安全设置

## 模块职责

config 模块负责 nl2cmd 项目的配置管理，包含：
- 默认配置模板定义
- 用户配置示例和最佳实践
- LLM 服务连接配置
- 安全策略和危险命令定义
- 用户界面和历史记录配置

## 配置文件结构

### 默认配置 (`default.json`) - 19行
**用途**: 系统内置的默认配置模板，确保基础功能正常运行

**实际配置内容**:
```json
{
  "llm": {
    "provider": "openai",
    "api_key": "",
    "base_url": "https://api.openai.com/v1",
    "model": "gpt-4",
    "timeout": 30
  },
  "safety": {
    "danger_commands": [
      "rm -rf", "sudo", "format", "fdisk", ":(){ :|:& };:"
    ],
    "require_confirmation": true
  }
}
```

### 用户配置 (`user.json`) - 35行
**用途**: 用户自定义配置的完整示例，展示所有可用选项

**实际配置内容**:
```json
{
  "llm": {
    "provider": "openai",
    "api_key": "${OPENAI_API_KEY}",
    "base_url": "https://api.openai.com/v1",
    "model": "gpt-4",
    "timeout": 30
  },
  "safety": {
    "danger_commands": [
      "rm -rf /", "sudo rm -rf", "format", "fdisk", "mkfs",
      "dd if=/dev/zero", ":(){ :|:& };:", "chmod -R 777 /",
      "shutdown", "reboot", "halt"
    ],
    "require_confirmation": true
  },
  "ui": {
    "show_context": true,
    "preview_commands": true,
    "confirm_execution": true,
    "show_execution_time": true
  },
  "history": {
    "max_entries": 100,
    "save_successful_only": false
  }
}
```

## 配置层次与优先级

### 配置加载顺序
1. **默认配置**: `config/default.json` (基础层)
2. **用户配置**: `~/.config/nl2cmd/user.json` (覆盖层)
3. **环境变量**: `NL2CMD_*` 系列变量 (最高优先级)

### 环境变量映射
```bash
NL2CMD_API_KEY      → config.llm.api_key
NL2CMD_BASE_URL     → config.llm.base_url
NL2CMD_MODEL        → config.llm.model
```

## 关键配置项详解

### LLM 配置 (`llm`)
- **`provider`**: LLM 服务提供商，当前仅支持 "openai"
- **`api_key`**: API 密钥，支持环境变量引用格式 `${VAR_NAME}`
- **`base_url`**: API 基础 URL，支持 OpenAI 兼容服务
- **`model`**: 使用的语言模型，默认 "gpt-4"
- **`timeout`**: API 请求超时时间（秒）

### 安全配置 (`safety`)
- **`danger_commands`**: 危险命令模式列表，用于匹配检测
- **`require_confirmation`**: 是否要求危险命令确认

#### 安全配置对比分析

| 配置文件 | 危险命令数量 | 覆盖范围 | 典型模式 |
|---------|-------------|---------|---------|
| `default.json` | 5种 | 基础防护 | `rm -rf`, `sudo`, `format` |
| `user.json` | 10种 | 扩展防护 | `rm -rf /`, `shutdown`, `reboot` |

### 用户界面配置 (`ui`) - 仅在 user.json 中
- **`show_context`**: 是否显示当前目录上下文
- **`preview_commands`**: 是否预览生成的命令
- **`confirm_execution`**: 是否确认执行
- **`show_execution_time`**: 是否显示执行时间

### 历史记录配置 (`history`) - 仅在 user.json 中
- **`max_entries`**: 最大历史记录条目数 (100)
- **`save_successful_only`**: 是否只保存成功的记录 (false)

## 安全策略

### 危险命令分类

#### 极危险命令 (default.json - 5种)
```json
["rm -rf", "sudo", "format", "fdisk", ":(){ :|:& };:"]
```

#### 扩展危险命令 (user.json - 10种)
```json
[
  "rm -rf /", "sudo rm -rf", "format", "fdisk", "mkfs",
  "dd if=/dev/zero", ":(){ :|;& };:", "chmod -R 777 /",
  "shutdown", "reboot", "halt"
]
```

### 安全机制
- **模式匹配**: 基于字符串包含的简单匹配
- **分级警告**: safe/warning/danger 三级安全分类
- **用户确认**: 危险操作需要显式用户确认

### 安全策略分析
- ✅ **基础防护**: 覆盖常见的系统破坏性命令
- ✅ **扩展配置**: 用户配置提供了更全面的保护
- ⚠️ **检测精度**: 基于字符串匹配可能存在误判
- ⚠️ **上下文缺失**: 未考虑命令的具体使用场景

## 配置管理最佳实践

### 环境变量使用
推荐在用户配置中使用环境变量引用：
```json
{
  "llm": {
    "api_key": "${OPENAI_API_KEY}",  // 推荐
    // "api_key": "sk-actual-key"    // 不推荐，安全风险
  }
}
```

### 自定义安全策略
用户可以根据需要扩展危险命令列表：
```json
{
  "safety": {
    "danger_commands": [
      // 添加项目特定的危险命令
      "docker rm -f",
      "kubectl delete namespace"
    ]
  }
}
```

### UI 个性化
根据使用习惯调整界面行为：
```json
{
  "ui": {
    "show_context": false,        // 生产环境可关闭
    "preview_commands": true,     // 建议开启
    "confirm_execution": true     // 安全考虑建议开启
  }
}
```

## 配置验证与错误处理

### 配置验证规则
- **必填字段**: `llm.provider`, `llm.api_key`
- **URL 格式**: `llm.base_url` 必须是有效的 HTTP/HTTPS URL
- **数值范围**: `llm.timeout` 应为正整数
- **数组类型**: `danger_commands` 必须是字符串数组

### 错误处理策略
- **配置文件缺失**: 使用默认配置，不中断程序
- **格式错误**: 静默处理，回退到默认值
- **API 密钥缺失**: 友好提示，引导用户配置

## 配置文件统计

### 文件分析
- **总文件数**: 2个配置文件
- **总行数**: 54行 (default.json: 19行, user.json: 35行)
- **配置项数**: 15个主要配置项
- **安全模式数**: 15种危险命令模式 (合并去重后)

### 配置覆盖度
- **LLM 配置**: ✅ 完全覆盖 (provider, api_key, base_url, model, timeout)
- **安全配置**: ✅ 完全覆盖 (danger_commands, require_confirmation)
- **UI 配置**: ⚠️ 仅在用户配置中定义
- **历史配置**: ⚠️ 仅在用户配置中定义

## 扩展指南

### 添加新的 LLM 提供商
```json
{
  "llm": {
    "provider": "anthropic",  // 新提供商
    "api_key": "${ANTHROPIC_API_KEY}",
    "base_url": "https://api.anthropic.com",
    "model": "claude-3-sonnet"
  }
}
```

### 自定义安全规则
```json
{
  "safety": {
    "danger_commands": [
      // 项目特定危险命令
      "production-db-drop",
      "rm -rf /var/log"
    ],
    "custom_rules": {
      // 未来可扩展的自定义规则
    }
  }
}
```

### 高级配置示例
```json
{
  "llm": {
    "provider": "openai",
    "api_key": "${OPENAI_API_KEY}",
    "base_url": "https://api.openai.com/v1",
    "model": "gpt-4-turbo",
    "timeout": 60,
    "temperature": 0.1,
    "max_tokens": 200
  },
  "safety": {
    "danger_commands": [
      // 扩展的安全列表
    ],
    "require_confirmation": true,
    "strict_mode": true,
    "allow_whitelist": ["git", "ls", "cat"]
  },
  "ui": {
    "show_context": true,
    "preview_commands": true,
    "confirm_execution": true,
    "show_execution_time": true,
    "color_output": true,
    "verbose_errors": false
  },
  "history": {
    "max_entries": 1000,
    "save_successful_only": false,
    "persist_to_file": true,
    "history_file": "~/.config/nl2cmd/history.json"
  }
}
```

## 常见问题 (FAQ)

### Q: 如何在不同环境中使用不同配置？
A: 使用环境变量 `NL2CMD_CONFIG` 指定不同的配置文件路径。

### Q: 配置文件支持相对路径吗？
A: 支持相对路径，但建议使用绝对路径或 `~/` 路径。

### Q: 如何验证配置文件格式是否正确？
A: 可以使用 `python -m json.tool config/user.json` 验证 JSON 格式。

### Q: 环境变量不生效怎么办？
A: 检查环境变量名称是否正确（必须是 `NL2CMD_*` 格式）。

### Q: 如何重置配置为默认值？
A: 删除用户配置文件 `~/.config/nl2cmd/user.json`，系统会自动使用默认配置。

## 相关文件清单

### 配置文件统计
- `default.json` - 默认配置模板 (19行) ✅ 已完整分析
- `user.json` - 用户配置示例 (35行) ✅ 已完整分析

### 相关模块
- `../src/nl2cmd/config.py` - 配置管理逻辑 (176行代码)
- `../src/nl2cmd/cli.py` - CLI 配置加载 (244行代码)
- `../../pyproject.toml` - 项目级配置 (81行配置)

### 配置目录
- `~/.config/nl2cmd/` - 用户配置目录（运行时创建）
- `~/.config/nl2cmd/user.json` - 用户配置文件（自动生成）

### 运行时配置文件
- `../../user.json` - 根目录用户配置（已忽略）
- `../../history.json` - 历史记录文件（已忽略）

## 建议与改进

### 配置增强建议
1. **配置验证**: 添加 JSON Schema 验证
2. **环境热重载**: 支持配置文件热重载
3. **配置模板**: 提供多种使用场景的配置模板
4. **配置迁移**: 自动配置版本迁移机制

### 安全增强建议
1. **智能匹配**: 使用正则表达式或语义分析
2. **上下文感知**: 考虑命令执行的具体上下文
3. **白名单机制**: 支持安全命令白名单
4. **审计日志**: 记录配置修改历史

---

*此文档由自适应架构师自动生成，最后更新: 2025-11-20 17:32:11*