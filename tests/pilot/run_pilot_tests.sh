#!/bin/bash
# 先验测试运行脚本

set -e

echo "=========================================="
echo "Music Flamingo 先验测试"
echo "=========================================="

# 检查 Python 环境
if ! command -v python &> /dev/null; then
    echo "❌ Python 未安装"
    exit 1
fi

# 检查 Playwright
echo ""
echo "检查 Playwright..."
if ! python -c "import playwright" 2>/dev/null; then
    echo "⚠️  Playwright 未安装"
    echo "正在安装..."
    pip install playwright
    playwright install chromium
fi

echo ""
echo "=========================================="
echo "开始先验测试"
echo "=========================================="

# Step 1: 浏览器访问测试
echo ""
echo "📍 Step 1: 浏览器访问测试"
echo "------------------------------------------"
python step1_browser_access.py
if [ $? -ne 0 ]; then
    echo "❌ Step 1 失败"
    exit 1
fi

read -p "按 Enter 继续到 Step 2..."

# Step 2: 元素识别
echo ""
echo "📍 Step 2: 页面元素识别"
echo "------------------------------------------"
echo "提示: 这一步会尝试自动识别页面元素"
echo "      如果自动识别失败，可以使用 Google Chrome MCP 辅助"
python step2_element_detection.py
if [ $? -ne 0 ]; then
    echo "❌ Step 2 失败"
    exit 1
fi

# 检查是否找到了足够的元素
if [ ! -f "element_config.json" ]; then
    echo "❌ 未生成 element_config.json"
    exit 1
fi

read -p "按 Enter 继续到 Step 3..."

# Step 3: 单个音频上传
echo ""
echo "📍 Step 3: 单个音频上传测试"
echo "------------------------------------------"
echo "提示: 这一步需要你提供一个测试音频文件路径"
python step3_single_upload.py
if [ $? -ne 0 ]; then
    echo "❌ Step 3 失败"
    exit 1
fi

read -p "按 Enter 继续到 Step 4..."

# Step 4: 结果解析
echo ""
echo "📍 Step 4: 结果解析测试"
echo "------------------------------------------"
python step4_result_parsing.py
if [ $? -ne 0 ]; then
    echo "❌ Step 4 失败"
    exit 1
fi

echo ""
echo "=========================================="
echo "✓ 先验测试完成！"
echo "=========================================="
echo ""
echo "生成的文件:"
echo "  - screenshots/        # 截图"
echo "  - results/            # 测试结果"
echo "  - element_config.json # 元素配置"
echo ""
echo "下一步:"
echo "  1. 检查 element_config.json 确认元素选择器正确"
echo "  2. 检查 results/step3_result.json 确认结果格式"
echo "  3. 如果一切正常，可以运行完整的自动化流程"
echo ""
