# 文档索引

## 📚 文档结构

```
docs/
├── INDEX.md                    # 本文件 - 文档索引
├── guides/                     # 操作指南
│   ├── SALAMI_TEST_GUIDE.md   # SALAMI 测试指南
│   ├── CHROME_MCP_GUIDE.md    # Chrome MCP 使用指南
│   ├── MANUAL_ELEMENT_DETECTION.md  # 手动元素检测指南
│   ├── AUTOMATION_GUIDE.md    # 自动化详细指南
│   └── DOCKER_SETUP.md        # Docker 配置说明
├── references/                 # 参考资料
│   ├── SALAMI_ANNOTATION_GUIDE.md  # SALAMI 标注格式说明
│   ├── SALAMI_QUICK_REF.md    # SALAMI 快速参考
│   └── BALLROOM_INFO.md       # Ballroom 数据集信息
└── PROJECT_STATUS.md          # 项目状态和路线图
```

## 🚀 快速开始

### 新手入门
1. [快速开始指南](../GETTING_STARTED.md) - 5 分钟上手
2. [快速参考](../QUICK_REFERENCE.md) - 常用命令速查
3. [项目概览](../README.md) - 项目整体介绍

### 完整文档
- [项目详细说明](../PROJECT_README.md) - 完整的项目文档
- [项目总结](../SUMMARY.md) - 已完成工作和下一步

## 📖 按主题浏览

### 测试相关

#### 先验测试（Pilot Tests）
- [先验测试 README](../tests/pilot/README.md) - 测试概览
- Step 1: 浏览器访问测试
- Step 2: 元素检测
- Step 3: 音频上传测试
- Step 4: 结果解析

#### SALAMI 数据集测试
- [SALAMI 测试指南](guides/SALAMI_TEST_GUIDE.md) - 完整测试流程
- [SALAMI 标注说明](references/SALAMI_ANNOTATION_GUIDE.md) - 标注格式详解
- [SALAMI 快速参考](references/SALAMI_QUICK_REF.md) - 快速查询

### 工具和技术

#### Chrome MCP
- [Chrome MCP 使用指南](guides/CHROME_MCP_GUIDE.md) - 使用 Chrome MCP 辅助测试
- [手动元素检测](guides/MANUAL_ELEMENT_DETECTION.md) - 手动识别页面元素

#### 自动化
- [自动化指南](AUTOMATION_GUIDE.md) - 完整的自动化流程
- [Docker 配置](DOCKER_SETUP.md) - Docker 环境设置

### 数据集

#### SALAMI
- [标注格式](references/SALAMI_ANNOTATION_GUIDE.md)
- [快速参考](references/SALAMI_QUICK_REF.md)
- [测试指南](guides/SALAMI_TEST_GUIDE.md)

#### Ballroom
- [Ballroom 数据集信息](references/BALLROOM_INFO.md)

#### GTZAN
- 使用 `scripts/download_gtzan.py` 下载
- 使用 `scripts/verify_gtzan.py` 验证

## 🎯 按任务浏览

### 我想开始测试
1. 阅读 [快速开始](../GETTING_STARTED.md)
2. 运行先验测试：`cd tests/pilot && ./run_pilot_tests.sh`
3. 查看 [先验测试 README](../tests/pilot/README.md)

### 我想使用 SALAMI 数据集
1. 阅读 [SALAMI 标注说明](references/SALAMI_ANNOTATION_GUIDE.md)
2. 查看 [SALAMI 快速参考](references/SALAMI_QUICK_REF.md)
3. 按照 [SALAMI 测试指南](guides/SALAMI_TEST_GUIDE.md) 操作

### 我想使用 Chrome MCP
1. 阅读 [Chrome MCP 指南](guides/CHROME_MCP_GUIDE.md)
2. 在 Kiro 中配置 Chrome MCP
3. 用于元素检测和调试

### 我想配置 Docker
1. 阅读 [Docker 配置指南](DOCKER_SETUP.md)
2. 运行 `cd docker && docker-compose up -d`

### 我想了解项目状态
1. 查看 [项目总结](../SUMMARY.md)
2. 查看 [项目状态](PROJECT_STATUS.md)
3. 查看 [检查清单](../CHECKLIST.md)

## 📝 文档说明

### 根目录文档（data_collect/）

| 文件 | 用途 | 适合人群 |
|------|------|----------|
| README.md | 项目主页 | 所有人 |
| GETTING_STARTED.md | 快速开始 | 新手 |
| QUICK_REFERENCE.md | 命令速查 | 日常使用 |
| PROJECT_README.md | 完整文档 | 深入了解 |
| SUMMARY.md | 工作总结 | 了解进度 |
| CHECKLIST.md | 任务清单 | 跟踪任务 |

### docs/ 目录

#### guides/ - 操作指南
- 如何做某件事的详细步骤
- 包含示例和命令
- 适合跟着操作

#### references/ - 参考资料
- 概念和格式说明
- 快速查询表
- 适合查阅

### tests/pilot/ 目录
- 测试脚本和配置
- 测试结果和截图
- 测试相关的 README

## 🔍 搜索文档

### 按关键词

- **SALAMI**: [标注说明](references/SALAMI_ANNOTATION_GUIDE.md), [测试指南](guides/SALAMI_TEST_GUIDE.md), [快速参考](references/SALAMI_QUICK_REF.md)
- **Chrome MCP**: [使用指南](guides/CHROME_MCP_GUIDE.md)
- **Docker**: [配置指南](DOCKER_SETUP.md)
- **测试**: [先验测试](../tests/pilot/README.md), [自动化指南](AUTOMATION_GUIDE.md)
- **数据集**: [SALAMI](references/SALAMI_ANNOTATION_GUIDE.md), [Ballroom](references/BALLROOM_INFO.md)

## 📌 常用链接

### 外部资源
- [SALAMI 官网](https://ddmal.music.mcgill.ca/research/SALAMI/)
- [SALAMI GitHub](https://github.com/DDMAL/SALAMI)
- [Matching SALAMI](https://github.com/jblsmith/matching-salami)
- [Music Flamingo Demo](https://huggingface.co/spaces/nvidia/music-flamingo)

### 项目资源
- [GitHub 仓库](https://github.com/your-repo) (如果有)
- [问题追踪](https://github.com/your-repo/issues) (如果有)

## 💡 文档贡献

如果你想添加或更新文档：

1. **指南类文档** → 放在 `docs/guides/`
2. **参考类文档** → 放在 `docs/references/`
3. **项目级文档** → 放在根目录
4. **测试相关** → 放在 `tests/pilot/`

## 🆘 获取帮助

1. 先查看 [快速参考](../QUICK_REFERENCE.md)
2. 查看相关的指南文档
3. 查看 [项目总结](../SUMMARY.md) 了解当前状态
4. 查看测试截图和日志

## 📅 最后更新

- 2026-03-11: 创建文档索引，重组文档结构
- 添加 SALAMI 测试相关文档
- 整理 Chrome MCP 和元素检测指南
