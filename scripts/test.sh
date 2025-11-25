#!/bin/bash

# nl2cmd 测试运行脚本
# 提供完整的测试运行、覆盖率报告和代码质量检查
# 强制使用 uv 作为项目管理工具

set -e  # 遇到错误立即退出

echo "🚀 nl2cmd 测试套件运行中..."
echo "================================"

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 强制使用 uv 作为项目管理工具
echo -e "${BLUE}🔧 使用 uv 作为项目管理工具${NC}"

# 检查 uv 是否安装
if ! command -v uv &> /dev/null; then
    echo -e "${RED}❌ 错误: 本项目必须使用 uv 作为项目管理工具${NC}"
    echo -e "${YELLOW}请安装 uv: curl -LsSf https://astral.sh/uv/install.sh | sh${NC}"
    exit 1
fi

echo -e "${GREEN}✅ uv 检查通过${NC}"

# 创建覆盖率目录
mkdir -p htmlcov

echo
echo -e "${GREEN}🔍 运行安全检查测试...${NC}"
uv run pytest tests/test_safety_working.py -v --tb=short

echo
echo -e "${GREEN}🔍 运行所有测试并生成覆盖率报告...${NC}"
uv run pytest tests/ -v --cov=src/nl2cmd --cov-report=term-missing --cov-report=html:htmlcov --cov-fail-under=70

echo
echo -e "${GREEN}🔧 运行代码质量检查...${NC}"

echo -e "${BLUE}检查代码风格和潜在问题...${NC}"
uv run ruff check src/ tests/

echo -e "${BLUE}检查代码格式...${NC}"
uv run ruff format --check src/ tests/

echo -e "${BLUE}运行类型检查...${NC}"
uv run mypy src/ --ignore-missing-imports

echo
echo -e "${GREEN}📊 生成测试报告...${NC}"

# 统计测试结果
echo "================================"
echo -e "${BLUE}📈 测试统计信息:${NC}"

if [ -f "htmlcov/index.html" ]; then
    echo -e "${GREEN}✅ 覆盖率报告已生成: htmlcov/index.html${NC}"
fi

# 显示测试文件数量
test_files=$(find tests/ -name "*.py" | wc -l)
echo -e "${BLUE}测试文件数量: ${test_files}${NC}"

# 显示代码行数
total_lines=$(find src/ -name "*.py" -exec wc -l {} + | tail -1 | awk '{print $1}')
echo -e "${BLUE}源代码行数: ${total_lines}${NC}"

echo
echo -e "${GREEN}🎉 测试套件运行完成！${NC}"

# 如果有覆盖率报告，提供查看选项
if [ -f "htmlcov/index.html" ]; then
    echo
    echo -e "${YELLOW}💡 查看覆盖率报告:${NC}"
    echo "  - 在浏览器中打开: open htmlcov/index.html"
    echo "  - 或直接访问: file://$(pwd)/htmlcov/index.html"
fi

echo
echo -e "${BLUE}🔧 UV 项目管理工具 (强制使用):${NC}"
echo "  - 运行测试套件: ./scripts/test.sh 或 uv run scripts/test.sh"
echo "  - 运行安全测试: uv run pytest tests/test_safety_working.py -v"
echo "  - 覆盖率测试: uv run pytest tests/ --cov=src/nl2cmd --cov-report=html"
echo "  - 代码检查: uv run ruff check src/ tests/"
echo "  - 代码格式化: uv run ruff format src/ tests/"
echo "  - 类型检查: uv run mypy src/ --ignore-missing-imports"
echo "  - 安装依赖: uv sync --dev"
echo "  - 运行应用: uv run python -m nl2cmd"
echo ""
echo -e "${YELLOW}📝 提示: 本项目强制使用 uv 作为项目管理工具${NC}"
echo -e "${YELLOW}        所有Python操作必须通过 uv run 执行${NC}"