# Music Flamingo 自动化测试项目

## 项目结构

```
data_collect/
├── scripts/                    # Python 脚本
│   ├── download_gtzan.py      # 下载 GTZAN 数据集
│   ├── verify_gtzan.py        # 验证数据集
│   ├── music_flamingo_automation.py  # 主自动化脚本
│   └── run_test.sh            # 测试启动脚本
│
├── docs/                       # 文档
│   ├── AUTOMATION_GUIDE.md    # 自动化指南
│   ├── DOCKER_SETUP.md        # Docker 配置
│   ├── PROJECT_STATUS.md      # 项目状态
│   └── BALLROOM_INFO.md       # Ballroom 数据集说明
│
├── docker/                     # Docker 配置
│   ├── Dockerfile.audio-processing
│   ├── Dockerfile.openclaw
│   ├── docker-compose.yml
│   └── docker-entrypoint.sh
│
├── tests/                      # 测试
│   └── pilot/                 # 先验测试
│       ├── README.md          # 测试说明
│       ├── step1_browser_access.py
│       ├── step2_element_detection.py
│       ├── step3_single_upload.py
│       ├── step4_result_parsing.py
│       ├── run_pilot_tests.sh
│       └── mcp_helper.md      # Chrome MCP 使用指南
│
├── datasets/                   # 数据集
│   └── gtzan/                 # GTZAN 数据集 (999 首)
│
├── results/                    # 测试结果
│
├── requirements.txt            # Python 依赖
├── .env.example               # 环境变量模板
└── README.md                  # 主说明文档
```

## 快速开始

### 1. 准备数据集

```bash
cd data_collect

# 安装依赖
pip install -r requirements.txt

# 下载 GTZAN 数据集
python scripts/download_gtzan.py

# 验证数据集
python scripts/verify_gtzan.py
```

### 2. 运行先验测试

先验测试会分步验证自动化流程的每个环节：

```bash
cd tests/pilot

# 运行所有先验测试
./run_pilot_tests.sh

# 或者单独运行每一步
python step1_browser_access.py    # 测试浏览器访问
python step2_element_detection.py # 识别页面元素
python step3_single_upload.py     # 测试单个上传
python step4_result_parsing.py    # 测试结果解析
```

**重要**: 如果自动识别元素失败，请参考 `mcp_helper.md` 使用 Chrome MCP 辅助。

### 3. 运行完整测试

先验测试通过后，运行完整的自动化流程：

```bash
cd data_collect

# 使用 Docker（推荐）
cd docker
docker-compose build
docker-compose up -d
docker exec audio-sandbox python /workspace/project/scripts/music_flamingo_automation.py --max-samples 10

# 或直接运行
python scripts/music_flamingo_automation.py --max-samples 10
```

## 工作流程

```
1. 数据准备
   ├── 下载 GTZAN 数据集 (999 首音频)
   └── 验证数据完整性

2. 先验测试 (tests/pilot/)
   ├── Step 1: 浏览器访问测试
   ├── Step 2: 页面元素识别
   ├── Step 3: 单个音频上传
   └── Step 4: 结果解析测试

3. 完整自动化
   ├── 批量上传音频到 musicflamingo.org
   ├── 发送流派识别 prompt
   ├── 接收并解析结果
   └── 计算准确率并生成报告

4. 结果分析
   ├── 总体准确率
   ├── 各流派准确率
   └── 错误案例分析
```

## 使用 Chrome MCP

Chrome MCP 可以帮助你：
- 自动发现页面元素
- 生成准确的选择器
- 调试自动化问题

详见: `tests/pilot/mcp_helper.md`

## 配置

### 环境变量

复制 `.env.example` 到 `.env` 并配置：

```bash
cp .env.example .env
```

编辑 `.env`:
```env
MINIMAX_API_KEY=your_api_key_here
MUSIC_FLAMINGO_URL=https://musicflamingo.org/
MAX_SAMPLES=100
TEST_METHOD=browser
```

### 元素选择器

先验测试会生成 `tests/pilot/element_config.json`，包含页面元素选择器：

```json
{
  "file_upload": "input[type='file']",
  "prompt_input": "textarea#prompt",
  "submit_button": "button.submit-btn",
  "result_area": "div.result-container"
}
```

## 文档

- [自动化指南](docs/AUTOMATION_GUIDE.md) - 详细使用说明
- [Docker 配置](docs/DOCKER_SETUP.md) - Docker 环境说明
- [项目状态](docs/PROJECT_STATUS.md) - 当前进度和路线图
- [先验测试](tests/pilot/README.md) - 测试步骤说明
- [Chrome MCP](tests/pilot/mcp_helper.md) - MCP 使用指南

## 依赖

### Python 包
- datasets - Hugging Face 数据集
- playwright - 浏览器自动化
- pandas - 数据处理
- tqdm - 进度条

### 系统依赖
- Docker (可选，推荐)
- Chrome/Chromium 浏览器
- FFmpeg (音频处理)

## 故障排除

### 浏览器无法启动

```bash
# 安装 Playwright 浏览器
playwright install chromium
```

### 元素找不到

1. 运行 `step2_element_detection.py` 重新识别
2. 使用 Chrome MCP 辅助识别
3. 手动检查页面结构并更新 `element_config.json`

### 上传失败

- 检查音频文件格式（支持 WAV, MP3）
- 检查文件大小限制
- 检查网络连接
- 查看浏览器控制台错误

### 结果解析失败

- 检查 `tests/pilot/results/step3_result.json`
- 改进 `step4_result_parsing.py` 中的解析逻辑
- 使用 Chrome MCP 查看实际结果格式

## 贡献

欢迎提交 Issue 和 Pull Request！

## 许可

本项目仅用于研究目的。

## 联系

如有问题，请查看文档或提交 Issue。
