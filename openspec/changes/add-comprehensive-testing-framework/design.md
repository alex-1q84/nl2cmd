# Design: nl2cmd 测试框架

## Context
nl2cmd 作为安全敏感的命令生成工具，需要建立完善的测试体系来确保：
1. **安全性**：危险命令检测的100%准确性
2. **可靠性**：API客户端的错误处理和恢复能力
3. **用户体验**：CLI接口的友好性和一致性
4. **可维护性**：代码变更时的回归测试保护

## Goals / Non-Goals
- Goals:
  - 实现90%+的代码覆盖率
  - 建立快速反馈的测试循环（<30秒）
  - 提供全面的边界测试和错误处理测试
  - 支持并行测试执行
- Non-Goals:
  - UI界面测试（CLI工具无UI）
  - 分布式系统测试（单机工具）
  - 浏览器兼容性测试

## Decisions

### 测试框架选择
- **Decision**: 使用pytest作为主要测试框架
- **Rationale**:
  - Python生态系统标准，文档丰富
  - 强大的fixture系统和插件生态
  - 支持参数化测试和并行执行
  - 内置覆盖率集成
- **Alternatives considered**: unittest（功能有限），nose2（维护不活跃）

### 模拟策略
- **Decision**: 使用pytest-mock进行API模拟
- **Rationale**:
  - 轻量级，无需额外的模拟服务器
  - 与pytest深度集成
  - 支持复杂的交互场景模拟
  - 易于维护和理解
- **Alternatives considered**: requests-mock（仅限HTTP），VCR.js（记录回放，过于复杂）

### 测试数据管理
- **Decision**: 使用pytest fixture管理测试数据
- **Rationale**:
  - 自动化的setUp/tearDown
  - 支持参数化和复用
  - 作用域控制（function/class/module/session）
  - 内置依赖注入机制

## Risks / Trade-offs

### 性能测试复杂性
- **Risk**: 模拟环境可能无法完全反映真实性能特征
- **Mitigation**:
  - 使用真实的HTTP客户端进行集成测试
  - 建立性能基准测试
  - 定期在生产环境验证性能指标

### API依赖管理
- **Risk**: 过度依赖模拟可能导致与真实API行为不一致
- **Mitigation**:
  - 定期使用真实API进行端到端测试
  - 维护最新的API响应示例
  - 监控OpenAI API变更日志

### 测试数据隐私
- **Risk**: 测试中可能包含敏感的用户查询或命令
- **Mitigation**:
  - 使用脱敏的测试数据
  - 避免在测试中使用真实API密钥
  - 测试日志中过滤敏感信息

## Migration Plan

### 阶段1：基础设置（第1天）
1. 创建测试目录结构
2. 配置pytest和覆盖率
3. 设置基本fixture

### 阶段2：核心测试（第2-3天）
1. 实现配置管理测试
2. 添加工具函数测试
3. 建立安全检查测试

### 阶段3：集成测试（第4天）
1. LLM客户端测试
2. CLI接口测试
3. 端到端工作流测试

### 阶段4：性能和文档（第5天）
1. 性能基准测试
2. 测试文档编写
3. CI/CD集成

## Open Questions
- 是否需要添加性能回归测试到CI/CD管道？
- 如何处理OpenAI API的速率限制在测试中的影响？
- 是否需要添加随机化测试用例来发现边界问题？