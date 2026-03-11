# Music Flamingo 自动化测试项目

## 📁 项目结构

```
data_collect/
├── scripts/          # Python 脚本
├── docs/            # 文档
├── docker/          # Docker 配置
├── tests/pilot/     # 先验测试
├── datasets/        # 数据集
└── results/         # 测试结果
```

## 🚀 快速开始

```bash
# 1. 下载数据集
python scripts/download_gtzan.py

# 2. 运行先验测试
cd tests/pilot && ./run_pilot_tests.sh

# 3. 运行测试
python scripts/music_flamingo_automation.py --max-samples 10
```

## 📚 文档导航

| 文档 | 说明 |
|------|------|
| [📑 文档索引](docs/INDEX.md) | 完整文档目录 |
| [🎯 开始使用](GETTING_STARTED.md) | 新手指南，三步开始 |
| [⚡ 快速参考](QUICK_REFERENCE.md) | 常用命令和故障排除 |
| [📖 完整说明](PROJECT_README.md) | 详细项目文档 |
| [📝 项目总结](SUMMARY.md) | 整理总结和下一步 |
| [🧪 先验测试](tests/pilot/README.md) | 测试步骤说明 |

## 🎯 推荐阅读顺序

1. **新手**: [GETTING_STARTED.md](GETTING_STARTED.md) → [QUICK_REFERENCE.md](QUICK_REFERENCE.md)
2. **开发**: [PROJECT_README.md](PROJECT_README.md) → [文档索引](docs/INDEX.md)
3. **测试**: [tests/pilot/README.md](tests/pilot/README.md) → [SALAMI 测试](docs/guides/SALAMI_TEST_GUIDE.md)

---

## 数据集信息

### 1. 标注数据 ✓
- 位置: `datasets/salami/`
- 包含: 1359 首歌曲的结构标注
- 来源: GitHub (https://github.com/DDMAL/salami-data-public)

### 2. YouTube 配对列表 ✓
- 位置: `datasets/matching-salami/`
- 包含: 671 个 SALAMI ID 与 YouTube 视频的配对
- 来源: GitHub (https://github.com/jblsmith/matching-salami)

### 3. 音频文件（进行中）
- 位置: `datasets/salami_audio/`
- 目标: 100 首歌曲
- 当前: 2 首已下载

## 使用方法

### 下载音频
```bash
# 下载 100 首（默认）
python download_salami_audio.py

# 下载指定数量
python download_salami_audio.py -n 50

# 指定输出目录
python download_salami_audio.py -o /path/to/output
```

### 探索数据集
```bash
python explore_salami.py
```

## 注意事项

1. 部分 YouTube 视频可能已被删除或不可用
2. 下载速度取决于网络状况
3. 音频文件会自动转换为 MP3 格式
4. 已下载的文件会被自动跳过

## 数据集结构

```
datasets/
├── salami/                    # 标注数据
│   ├── annotations/          # 1359 个标注文件
│   └── metadata/             # 元数据
├── matching-salami/          # YouTube 配对
│   └── salami_youtube_pairings.csv
└── salami_audio/             # 音频文件（MP3）
    ├── 3.mp3
    ├── 5.mp3
    └── ...
```

## 下载 GTZAN 数据集

GTZAN 是经典的音乐流派分类数据集，包含 999 首音频（每个流派约 100 首），10 个流派。

### 使用 Hugging Face（推荐）
```bash
# 安装依赖
pip install datasets

# 下载数据集
python download_gtzan.py --source huggingface

# 验证数据集
python verify_gtzan.py
```

数据集将保存到 `datasets/gtzan/` 目录。

### 数据集信息
- 总计: 999 首音频
- 流派: blues, classical, country, disco, hiphop, jazz, metal, pop, reggae, rock
- 采样率: 32000 Hz
- 格式: WAV
- 每首时长: 约 30 秒

## 下一步

继续运行下载脚本直到获得 100 首音频文件。
