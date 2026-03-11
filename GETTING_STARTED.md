# 开始使用

## 🎯 目标

自动测试 Music Flamingo 模型在 GTZAN 数据集上的流派识别准确率。

## 📋 前置条件

- Python 3.11+
- Chrome/Chromium 浏览器
- Docker (可选)
- 网络连接

## 🚀 三步开始

### Step 1: 准备环境

```bash
# 克隆或进入项目目录
cd data_collect

# 安装 Python 依赖
pip install -r requirements.txt

# 安装 Playwright 浏览器
playwright install chromium
```

### Step 2: 下载数据集

```bash
# 下载 GTZAN 数据集 (999 首音频，约 1.26 GB)
python scripts/download_gtzan.py

# 验证数据集
python scripts/verify_gtzan.py
```

预期输出：
```
✓ 数据集加载成功!
数据集大小: 999 个样本

流派分布:
  blues       : 100 首
  classical   : 100 首
  country     : 100 首
  ...
```

### Step 3: 运行先验测试

```bash
cd tests/pilot

# 运行所有先验测试
./run_pilot_tests.sh
```

这会依次运行：
1. ✅ 浏览器访问测试
2. ✅ 页面元素识别
3. ✅ 单个音频上传
4. ✅ 结果解析测试

## 🔍 先验测试详解

### Step 1: 浏览器访问测试

**目的**: 验证能否访问 musicflamingo.org

```bash
python step1_browser_access.py
```

**预期结果**:
- 浏览器自动打开
- 访问 Music Flamingo 网站
- 保存截图到 `screenshots/step1_homepage.png`
- 打印页面标题

**如果失败**:
- 检查网络连接
- 检查 Playwright 是否正确安装
- 查看错误信息

### Step 2: 页面元素识别

**目的**: 找到上传按钮、输入框等关键元素

```bash
python step2_element_detection.py
```

**预期结果**:
- 找到文件上传元素
- 找到 prompt 输入框
- 找到提交按钮
- 生成 `element_config.json`

**如果自动识别失败**:

使用 **Chrome MCP** 辅助（推荐）:

1. 在 Kiro 中说：
   ```
   请使用 Chrome MCP 打开 https://musicflamingo.org/ 
   并帮我找到文件上传、prompt 输入框和提交按钮的选择器
   ```

2. Chrome MCP 会返回类似：
   ```json
   {
     "file_upload": "input[type='file']#audio-upload",
     "prompt_input": "textarea.prompt-input",
     "submit_button": "button.submit-btn"
   }
   ```

3. 将这些选择器保存到 `element_config.json`

详见: [mcp_helper.md](tests/pilot/mcp_helper.md)

### Step 3: 单个音频上传

**目的**: 测试完整的上传和识别流程

```bash
python step3_single_upload.py
```

**需要准备**:
- 一个测试音频文件（WAV 或 MP3 格式）
- 可以从 GTZAN 数据集中提取一个

**预期结果**:
- 成功上传音频
- 等待处理完成（可能需要 1-2 分钟）
- 获取识别结果
- 保存到 `results/step3_result.json`

**如果上传失败**:
- 检查文件格式和大小
- 使用 Chrome MCP 观察上传过程
- 查看浏览器控制台错误

### Step 4: 结果解析

**目的**: 验证能否从响应中提取流派

```bash
python step4_result_parsing.py
```

**预期结果**:
- 测试多种响应格式
- 正确提取流派名称
- 更新 `results/step3_result.json`

## ✅ 先验测试通过后

如果所有先验测试都通过，你可以：

### 选项 1: 小规模测试

```bash
cd data_collect
python scripts/music_flamingo_automation.py --max-samples 10
```

测试 10 个样本，快速验证完整流程。

### 选项 2: 使用 Docker

```bash
cd docker
docker-compose build
docker-compose up -d
docker exec audio-sandbox python /workspace/project/scripts/music_flamingo_automation.py --max-samples 10
```

### 选项 3: 完整测试

```bash
python scripts/music_flamingo_automation.py --max-samples 999
```

测试全部 999 个样本（需要较长时间）。

## 📊 查看结果

测试完成后，结果保存在 `results/` 目录：

```bash
# 查看最新结果
ls -lt results/

# 查看 JSON 结果
cat results/results_*.json | jq '.accuracy'

# 查看 CSV 结果
head results/results_*.csv
```

结果包含：
- 总体准确率
- 各流派准确率
- 每个样本的预测结果
- 错误案例

## 🐛 故障排除

### 问题 1: Playwright 浏览器未安装

```bash
playwright install chromium
```

### 问题 2: 元素找不到

1. 重新运行 `step2_element_detection.py`
2. 使用 Chrome MCP 辅助识别
3. 手动更新 `element_config.json`

### 问题 3: 上传超时

- 增加等待时间（修改脚本中的 `max_wait`）
- 检查网络连接
- 查看 Music Flamingo 网站是否有排队提示

### 问题 4: 结果解析失败

- 查看 `results/step3_result.json` 中的原始响应
- 改进 `step4_result_parsing.py` 中的解析逻辑
- 使用 Chrome MCP 查看实际结果格式

## 📚 更多文档

- [完整项目说明](PROJECT_README.md)
- [自动化指南](docs/AUTOMATION_GUIDE.md)
- [Docker 配置](docs/DOCKER_SETUP.md)
- [Chrome MCP 使用](tests/pilot/mcp_helper.md)

## 💡 提示

1. **先运行先验测试**: 不要跳过先验测试，它们能帮你发现问题
2. **使用 Chrome MCP**: 如果自动识别失败，Chrome MCP 是最好的帮手
3. **小规模测试**: 先测试 10 个样本，确认流程正常后再运行完整测试
4. **保存截图**: 每一步都会保存截图，出问题时可以查看
5. **查看日志**: 脚本会打印详细日志，帮助定位问题

## 🎉 预期结果

根据 Music Flamingo 官网数据，该模型在音乐理解任务上表现优异。我们的测试将验证其在 GTZAN 数据集上的实际表现。

祝测试顺利！🚀
