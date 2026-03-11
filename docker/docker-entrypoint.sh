#!/bin/bash
set -e

# 初始化 Playwright 浏览器（如果需要）
if [ ! -d "$PLAYWRIGHT_BROWSERS_PATH/chromium-"* ]; then
    echo "Installing Playwright browsers..."
    npx playwright install chromium
fi

# 执行传入的命令
exec "$@"
