# 快速参考

## 🚀 一键命令

```bash
# 1. 下载数据集
python scripts/download_gtzan.py && python scripts/verify_gtzan.py

# 2. 运行先验测试
cd tests/pilot && ./run_pilot_tests.sh

# 3. 小规模测试
python scripts/music_flamingo_automation.py --max-samples 10

# 4. 完整测试
python scripts/music_flamingo_automation.py --max-samples 999
```

## 📁 关键文件

| 文件 | 路径 | 用途 |
|------|------|------|
| 主脚本 | `scripts/music_flamingo_automation.py` | 自动化测试 |
| 元素配置 | `tests/pilot/element_config.json` | 页面选择器 |
| 测试结果 | `results/results_*.json` | 测试结果 |
| 环境变量 | `.env` | 配置 |

## 🔧 常用命令

### 数据集
```bash
# 下载
python scripts/download_gtzan.py

# 验证
python scripts/verify_gtzan.py

# 查看信息
ls -lh datasets/gtzan/
```

### 先验测试
```bash
cd tests/pilot

# 全部测试
./run_pilot_tests.sh

# 单独测试
python step1_browser_access.py
python step2_element_detection.py
python step3_single_upload.py
python step4_result_parsing.py
```

### 自动化测试
```bash
# 测试 N 个样本
python scripts/music_flamingo_automation.py --max-samples N

# 指定输出目录
python scripts/music_flamingo_automation.py --output my_results

# 使用 API 方式
python scripts/music_flamingo_automation.py --method api
```

### Docker
```bash
cd docker

# 构建
docker-compose build

# 启动
docker-compose up -d

# 运行测试
docker exec audio-sandbox python /workspace/project/scripts/music_flamingo_automation.py --max-samples 10

# 查看日志
docker-compose logs -f audio-sandbox

# 停止
docker-compose down
```

## 🐛 故障排除

### Playwright 问题
```bash
# 安装浏览器
playwright install chromium

# 重新安装
pip uninstall playwright
pip install playwright
playwright install chromium
```

### 元素找不到
```bash
# 重新识别
cd tests/pilot
python step2_element_detection.py

# 使用 Chrome MCP（在 Kiro 中）
# "请使用 Chrome MCP 打开 musicflamingo.org 并找到上传按钮"
```

### 权限问题
```bash
# 修复脚本权限
chmod +x tests/pilot/run_pilot_tests.sh
chmod +x scripts/run_test.sh
chmod +x docker/docker-entrypoint.sh
```

### 清理
```bash
# 清理结果
rm -rf results/* tests/pilot/results/* tests/pilot/screenshots/*

# 清理 Docker
docker-compose down -v
docker system prune -a
```

## 📊 查看结果

```bash
# 列出结果
ls -lt results/

# 查看准确率
cat results/results_*.json | jq '.accuracy'

# 查看流派统计
cat results/results_*.json | jq '.results[] | select(.correct == false)'

# 打开 CSV
open results/results_*.csv
```

## 🔍 调试

```bash
# 查看截图
open tests/pilot/screenshots/

# 查看测试结果
cat tests/pilot/results/step3_result.json | jq

# 查看元素配置
cat tests/pilot/element_config.json | jq

# 查看日志
tail -f automation.log
```

## 📚 文档快速链接

- [开始使用](GETTING_STARTED.md) - 新手指南
- [项目说明](PROJECT_README.md) - 完整文档
- [测试说明](tests/pilot/README.md) - 先验测试
- [MCP 使用](tests/pilot/mcp_helper.md) - Chrome MCP
- [总结](SUMMARY.md) - 项目总结

## 💡 提示

1. **先运行先验测试** - 不要跳过
2. **使用 Chrome MCP** - 最好的调试工具
3. **小规模测试** - 先测 10 个样本
4. **保存截图** - 出问题时很有用
5. **查看日志** - 详细的错误信息

## 🎯 测试流程

```
准备 → 先验测试 → 验证 → 小规模测试 → 完整测试
 ↓         ↓         ↓         ↓            ↓
数据集   4个步骤   配置文件   10样本      999样本
```

## ⚡ 快速故障排除

| 问题 | 解决方案 |
|------|----------|
| 浏览器无法启动 | `playwright install chromium` |
| 元素找不到 | 使用 Chrome MCP 重新识别 |
| 上传失败 | 检查文件格式和大小 |
| 结果解析失败 | 查看 `step3_result.json` |
| 权限错误 | `chmod +x *.sh` |
| Docker 问题 | `docker-compose down && docker-compose up -d` |

## 📞 需要帮助？

1. 查看 [GETTING_STARTED.md](GETTING_STARTED.md)
2. 查看 [tests/pilot/README.md](tests/pilot/README.md)
3. 使用 Chrome MCP 调试
4. 查看截图和日志
