# Music Flamingo 自动化测试

自动测试 Music Flamingo 模型在不同音乐理解任务上的表现，支持多数据集、多指标、可配置 prompt。

## 项目结构

```
data_collect/
├── tests/
│   ├── run_test.py              # 统一测试入口
│   ├── configs/                 # 测试配置（YAML）
│   │   ├── salami_basic.yaml
│   │   ├── ballroom_basic.yaml
│   │   ├── ballroom_waltz.yaml
│   │   ├── gtzan_genre.yaml
│   │   └── custom_example.yaml
│   ├── framework/               # 测试框架
│   │   ├── dataset_adapters.py  # 数据集加载
│   │   ├── prompt_templates.py  # Prompt 模板
│   │   ├── browser_engine.py    # Playwright 浏览器操作
│   │   ├── evaluators.py        # 评估器（MiniMax/规则/人工）
│   │   ├── test_config.py       # 配置结构
│   │   └── test_engine.py       # 核心引擎
│   └── pilot/                   # 先验测试（调试用）
├── scripts/                     # 数据下载脚本
├── datasets/                    # 数据集
│   ├── salami/                  # SALAMI 结构标注
│   ├── ballroom/                # Ballroom BPM/拍号
│   └── gtzan/                   # GTZAN 流派分类
├── results/                     # 测试结果
├── docs/                        # 参考文档
└── requirements.txt
```

## 快速开始

### 1. 安装依赖

```bash
cd data_collect
pip install -r requirements.txt
playwright install chromium
```

### 2. 配置环境变量

```bash
cp .env.example .env
# 编辑 .env，填入 MINIMAX_API_KEY
```

### 3. 运行测试

```bash
# 用配置文件运行
python tests/run_test.py --config tests/configs/salami_basic.yaml

# 命令行快速运行
python tests/run_test.py --dataset ballroom --prompt ballroom_bpm_basic --max 5

# 查看可用的 prompt 模板
python tests/run_test.py --list-templates

# 查看数据集可用样本
python tests/run_test.py --list-samples ballroom
```

## 测试框架

### 核心概念

框架由四个可插拔组件组成：

| 组件 | 文件 | 作用 |
|------|------|------|
| 数据集适配器 | `dataset_adapters.py` | 加载标注、提取 ground truth |
| Prompt 模板 | `prompt_templates.py` | 为不同任务生成 prompt |
| 浏览器引擎 | `browser_engine.py` | 上传音频、提交、获取响应 |
| 评估器 | `evaluators.py` | 对比响应和 ground truth |

### 支持的数据集

| 数据集 | 测试指标 | 样本数 |
|--------|----------|--------|
| SALAMI | 音乐结构分析（段落识别、顺序、时间点） | ~1359 |
| Ballroom | BPM 估计、拍号识别 | ~698 |
| GTZAN | 流派分类 | 999 |

### 支持的 Prompt 模板

```bash
python tests/run_test.py --list-templates
```

主要模板：
- `salami_structure_basic` / `salami_structure_detailed` / `salami_section_count`
- `ballroom_bpm_basic` / `ballroom_bpm_detailed` / `ballroom_tempo_only`
- `gtzan_genre_basic` / `gtzan_genre_detailed` / `gtzan_genre_comparison`
- `custom` - 自定义 prompt

### 支持的评估器

| 评估器 | 说明 |
|--------|------|
| `minimax` | 调用 MiniMax API 做结构化对比分析 |
| `rule_based` | 基于规则的简单评估（适合流派分类、BPM） |
| `manual` | 仅保存结果，不自动评分 |

## 配置文件

每个测试任务对应一个 YAML 配置文件：

```yaml
name: ballroom_waltz              # 测试名称
description: 华尔兹专项测试        # 描述
dataset: ballroom                  # 数据集
prompt_template: ballroom_bpm_detailed  # prompt 模板
prompt_variables:                  # 模板变量
  style: Waltz
  expected_bpm: "80-90"
sample_filter:                     # 样本过滤
  style: Waltz
max_samples: 10                    # 最大样本数
evaluator: minimax                 # 评估器
headless: false                    # 是否无头模式
wait_timeout: 180                  # 等待超时(秒)
```

### 新建测试任务

1. 复制一个现有的 YAML 配置
2. 修改 `dataset`、`prompt_template`、`sample_filter` 等
3. 运行 `python tests/run_test.py --config your_config.yaml`

### 自定义 Prompt

```yaml
name: my_custom_test
dataset: salami
prompt_template: custom
custom_prompt: >
  Describe the repetition patterns in this music.
  How many times does the main theme appear?
max_samples: 5
evaluator: manual
```

## 扩展

### 添加新数据集

在 `dataset_adapters.py` 中：
1. 创建一个继承 `DatasetAdapter` 的类
2. 实现 `get_available_samples`、`load_annotation`、`get_audio_path`、`extract_ground_truth`
3. 注册到 `ADAPTERS` 字典

### 添加新 Prompt 模板

在 `prompt_templates.py` 中：
1. 创建 `PromptTemplate` 实例
2. 注册到 `TEMPLATES` 字典

### 添加新评估器

在 `evaluators.py` 中：
1. 创建继承 `Evaluator` 的类
2. 实现 `evaluate` 方法
3. 注册到 `EVALUATORS` 字典

## 结果目录结构

每次测试运行会在 `results/{test_name}/` 下生成：

```
results/ballroom_bpm_basic/
├── summary.json                    # 汇总结果
├── screenshots/                    # 截图
├── ballroom_{sample_id}/
│   ├── annotation.json             # 标注数据
│   ├── model_response.json         # 模型响应
│   └── analysis.json               # 评估分析
└── ...
```

## 先验测试（调试用）

`tests/pilot/` 下的脚本用于分步调试浏览器自动化：

```bash
cd tests/pilot
python step1_browser_access.py      # 测试浏览器访问
python step2_element_detection.py   # 识别页面元素
python step3_salami_test.py         # SALAMI 单曲测试
python step3_ballroom_test.py       # Ballroom 单曲测试
```

页面元素配置保存在 `tests/pilot/element_config.json`。

## 参考文档

- [SALAMI 标注格式](docs/references/SALAMI_ANNOTATION_GUIDE.md)
- [SALAMI 快速参考](docs/references/SALAMI_QUICK_REF.md)
- [Ballroom 数据集](docs/BALLROOM_INFO.md)
- [Chrome MCP 使用](docs/guides/CHROME_MCP_GUIDE.md)
- [手动元素检测](docs/guides/MANUAL_ELEMENT_DETECTION.md)
- [SALAMI 测试指南](docs/guides/SALAMI_TEST_GUIDE.md)
