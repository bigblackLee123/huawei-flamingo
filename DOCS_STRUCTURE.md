# 📚 文档结构说明

## 文档组织原则

项目文档按照以下原则组织：

1. **根目录** - 快速开始和概览文档
2. **docs/** - 详细指南和参考资料
3. **tests/pilot/** - 测试相关文档

## 完整文档树

```
data_collect/
│
├── 📄 README.md                    # 项目主页，快速导航
├── 📄 GETTING_STARTED.md           # 新手快速开始（5分钟）
├── 📄 QUICK_REFERENCE.md           # 常用命令速查表
├── 📄 PROJECT_README.md            # 完整项目文档
├── 📄 SUMMARY.md                   # 项目总结和进度
├── 📄 CHECKLIST.md                 # 任务检查清单
├── 📄 DOCS_STRUCTURE.md            # 本文件 - 文档结构说明
│
├── 📁 docs/                        # 详细文档目录
│   ├── 📄 INDEX.md                 # 文档索引（推荐从这里开始）
│   │
│   ├── 📁 guides/                  # 操作指南（如何做）
│   │   ├── 📄 SALAMI_TEST_GUIDE.md        # SALAMI 测试完整指南
│   │   ├── 📄 CHROME_MCP_GUIDE.md         # Chrome MCP 使用指南
│   │   ├── 📄 MANUAL_ELEMENT_DETECTION.md # 手动元素检测指南
│   │   ├── 📄 AUTOMATION_GUIDE.md         # 自动化详细指南
│   │   └── 📄 DOCKER_SETUP.md             # Docker 配置说明
│   │
│   ├── 📁 references/              # 参考资料（是什么）
│   │   ├── 📄 SALAMI_ANNOTATION_GUIDE.md  # SALAMI 标注格式详解
│   │   ├── 📄 SALAMI_QUICK_REF.md         # SALAMI 快速参考
│   │   └── 📄 BALLROOM_INFO.md            # Ballroom 数据集信息
│   │
│   └── 📄 PROJECT_STATUS.md        # 项目状态和路线图
│
└── 📁 tests/pilot/                 # 先验测试
    ├── 📄 README.md                # 测试概览和步骤
    └── [测试脚本和配置文件]
```

## 文档分类

### 🚀 快速开始类（根目录）

适合：第一次使用项目的人

| 文件 | 用途 | 阅读时间 |
|------|------|----------|
| README.md | 项目概览和导航 | 2 分钟 |
| GETTING_STARTED.md | 快速上手指南 | 5 分钟 |
| QUICK_REFERENCE.md | 命令速查表 | 随时查阅 |

### 📖 详细文档类（根目录）

适合：深入了解项目

| 文件 | 用途 | 阅读时间 |
|------|------|----------|
| PROJECT_README.md | 完整项目说明 | 15 分钟 |
| SUMMARY.md | 工作总结和进度 | 5 分钟 |
| CHECKLIST.md | 任务清单 | 3 分钟 |

### 📚 指南类（docs/guides/）

适合：需要完成特定任务

| 文件 | 用途 | 何时使用 |
|------|------|----------|
| SALAMI_TEST_GUIDE.md | SALAMI 测试流程 | 使用 SALAMI 数据集时 |
| CHROME_MCP_GUIDE.md | Chrome MCP 使用 | 需要调试浏览器自动化时 |
| MANUAL_ELEMENT_DETECTION.md | 手动元素检测 | 自动检测失败时 |
| AUTOMATION_GUIDE.md | 自动化详细说明 | 配置自动化流程时 |
| DOCKER_SETUP.md | Docker 配置 | 使用 Docker 环境时 |

### 📑 参考类（docs/references/）

适合：查询具体信息

| 文件 | 用途 | 何时使用 |
|------|------|----------|
| SALAMI_ANNOTATION_GUIDE.md | SALAMI 标注格式 | 理解标注含义时 |
| SALAMI_QUICK_REF.md | SALAMI 快速查询 | 快速查找标签含义 |
| BALLROOM_INFO.md | Ballroom 数据集 | 使用 Ballroom 数据时 |

### 🧪 测试类（tests/pilot/）

适合：运行测试

| 文件 | 用途 | 何时使用 |
|------|------|----------|
| README.md | 测试步骤说明 | 运行先验测试时 |

## 使用建议

### 场景 1：我是新手，第一次使用

```
1. README.md (2分钟) - 了解项目
   ↓
2. GETTING_STARTED.md (5分钟) - 快速上手
   ↓
3. tests/pilot/README.md (5分钟) - 运行测试
   ↓
4. QUICK_REFERENCE.md (随时) - 查询命令
```

### 场景 2：我要使用 SALAMI 数据集

```
1. docs/INDEX.md - 找到 SALAMI 相关文档
   ↓
2. docs/references/SALAMI_ANNOTATION_GUIDE.md - 理解标注格式
   ↓
3. docs/references/SALAMI_QUICK_REF.md - 快速参考
   ↓
4. docs/guides/SALAMI_TEST_GUIDE.md - 运行测试
```

### 场景 3：我要调试浏览器自动化

```
1. docs/guides/CHROME_MCP_GUIDE.md - 学习使用 Chrome MCP
   ↓
2. docs/guides/MANUAL_ELEMENT_DETECTION.md - 手动检测元素
   ↓
3. tests/pilot/README.md - 运行测试验证
```

### 场景 4：我要配置 Docker

```
1. docs/guides/DOCKER_SETUP.md - Docker 配置指南
   ↓
2. docker/docker-compose.yml - 查看配置
   ↓
3. QUICK_REFERENCE.md - Docker 常用命令
```

### 场景 5：我要了解项目进度

```
1. SUMMARY.md - 查看工作总结
   ↓
2. CHECKLIST.md - 查看任务清单
   ↓
3. docs/PROJECT_STATUS.md - 查看详细状态
```

## 文档维护

### 添加新文档时

1. **操作指南** → 放在 `docs/guides/`
   - 文件名：`{主题}_GUIDE.md`
   - 内容：如何完成某个任务的步骤

2. **参考资料** → 放在 `docs/references/`
   - 文件名：`{主题}_REF.md` 或 `{主题}_INFO.md`
   - 内容：概念、格式、规范说明

3. **项目级文档** → 放在根目录
   - 文件名：大写，简短
   - 内容：项目整体相关

4. **测试文档** → 放在 `tests/pilot/`
   - 文件名：与测试相关
   - 内容：测试步骤、配置

### 更新文档索引

添加新文档后，记得更新：
- `docs/INDEX.md` - 添加到相应分类
- `README.md` - 如果是重要文档，添加到导航
- 本文件 - 更新文档树

## 文档编写规范

### 标题层级
- `#` - 文档标题（每个文件只有一个）
- `##` - 主要章节
- `###` - 子章节
- `####` - 细节说明

### 常用图标
- 📚 文档/书籍
- 📄 单个文档
- 📁 文件夹
- 🚀 快速开始
- ⚡ 快速/命令
- 📖 详细说明
- 📝 总结/笔记
- 🧪 测试
- 🔧 工具/配置
- 💡 提示
- ⚠️ 警告
- ❌ 错误
- ✅ 成功/完成
- 🎯 目标/任务

### 代码块
```bash
# 使用语言标识
command --option value
```

### 链接
- 相对路径：`[文本](../path/to/file.md)`
- 外部链接：`[文本](https://example.com)`

## 快速查找

### 我想找...

- **如何开始** → `GETTING_STARTED.md`
- **常用命令** → `QUICK_REFERENCE.md`
- **完整说明** → `PROJECT_README.md`
- **所有文档** → `docs/INDEX.md`
- **SALAMI 相关** → `docs/INDEX.md` → SALAMI 部分
- **测试相关** → `tests/pilot/README.md`
- **Docker 相关** → `docs/guides/DOCKER_SETUP.md`
- **Chrome MCP** → `docs/guides/CHROME_MCP_GUIDE.md`

## 文档更新日志

- 2026-03-11: 创建文档结构说明
- 2026-03-11: 重组文档，创建 guides/ 和 references/ 目录
- 2026-03-11: 添加 SALAMI 测试相关文档
- 2026-03-11: 创建文档索引 (INDEX.md)
