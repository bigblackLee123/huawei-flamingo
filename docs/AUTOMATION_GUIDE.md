# Music Flamingo 自动化测试指南

## 概述

这个自动化系统用于测试 Music Flamingo 模型在 GTZAN 数据集上的流派识别准确率。

## 工作流程

```
GTZAN 数据集 (999 首音频)
    ↓
上传到 musicflamingo.org
    ↓
发送流派识别 prompt
    ↓
接收模型输出
    ↓
与真实标签比对
    ↓
计算准确率并保存结果
```

## 快速开始

### 1. 构建 Docker 镜像

```bash
cd data_collect

# 构建音频处理容器
docker-compose build audio-sandbox

# 构建浏览器自动化容器（如果需要）
docker-compose build openclaw-gateway
```

### 2. 启动容器

```bash
# 启动所有服务
docker-compose up -d

# 查看容器状态
docker-compose ps
```

### 3. 运行测试

#### 方式 A: 在容器内运行

```bash
# 进入音频处理容器
docker exec -it audio-sandbox bash

# 运行测试（测试 10 个样本）
cd /workspace/project
python music_flamingo_automation.py --max-samples 10

# 运行完整测试（999 个样本）
python music_flamingo_automation.py
```

#### 方式 B: 直接从宿主机运行

```bash
docker exec audio-sandbox python /workspace/project/music_flamingo_automation.py --max-samples 10
```

## 配置选项

### 命令行参数

```bash
python music_flamingo_automation.py \
  --dataset datasets/gtzan \      # GTZAN 数据集路径
  --output results \               # 结果输出目录
  --max-samples 100 \              # 测试样本数（默认全部）
  --method browser                 # 测试方法: browser 或 api
```

### 环境变量

在 `docker-compose.yml` 中配置：

```yaml
environment:
  - MINIMAX_API_KEY=your_api_key_here
  - MUSIC_FLAMINGO_URL=https://musicflamingo.org/
```

## 目录结构

```
data_collect/
├── datasets/
│   └── gtzan/              # GTZAN 数据集
├── results/                # 测试结果输出
│   ├── results_20260311_143000.json
│   └── results_20260311_143000.csv
├── scripts/                # 辅助脚本
├── shared-data/            # 容器间共享数据
├── Dockerfile.audio-processing
├── Dockerfile.openclaw
├── docker-compose.yml
└── music_flamingo_automation.py
```

## 结果格式

### JSON 格式

```json
{
  "accuracy": 0.85,
  "total_samples": 100,
  "correct_predictions": 85,
  "results": [
    {
      "id": 0,
      "file": "blues.00000.wav",
      "true_genre": "blues",
      "predicted_genre": "blues",
      "correct": true,
      "response": "This is a blues song..."
    }
  ]
}
```

### CSV 格式

| id | file | true_genre | predicted_genre | correct | response |
|----|------|------------|-----------------|---------|----------|
| 0 | blues.00000.wav | blues | blues | True | This is... |

## 下一步实现

### 1. 浏览器自动化（Playwright）

需要实现 `test_with_browser()` 方法：

```python
async def test_with_browser(self, audio_file: str, prompt: str) -> str:
    from playwright.async_api import async_playwright
    
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page()
        
        # 1. 打开网站
        await page.goto('https://musicflamingo.org/')
        
        # 2. 上传音频
        await page.set_input_files('input[type="file"]', audio_file)
        
        # 3. 输入 prompt
        await page.fill('textarea', prompt)
        
        # 4. 点击提交
        await page.click('button[type="submit"]')
        
        # 5. 等待结果
        await page.wait_for_selector('.result')
        result = await page.text_content('.result')
        
        await browser.close()
        return result
```

### 2. API 集成（MiniMax）

如果 Music Flamingo 没有公开 API，可以使用 MiniMax API 作为替代：

```python
def test_with_api(self, audio_file: str, prompt: str) -> str:
    import requests
    
    # 上传音频到 MiniMax
    with open(audio_file, 'rb') as f:
        files = {'file': f}
        response = requests.post(
            'https://api.minimax.com/v1/audio/analyze',
            files=files,
            headers={'Authorization': f'Bearer {MINIMAX_API_KEY}'},
            data={'prompt': prompt}
        )
    
    return response.json()['result']
```

## 故障排除

### 容器无法启动

```bash
# 查看日志
docker-compose logs audio-sandbox

# 重新构建
docker-compose build --no-cache audio-sandbox
```

### 数据集路径问题

确保 GTZAN 数据集已下载：

```bash
python download_gtzan.py
python verify_gtzan.py
```

### 权限问题

```bash
# 修复权限
chmod +x docker-entrypoint.sh
chmod -R 755 datasets/
```

## 性能优化

### 并行处理

可以修改脚本支持多线程：

```python
from concurrent.futures import ThreadPoolExecutor

with ThreadPoolExecutor(max_workers=5) as executor:
    futures = [executor.submit(self.test_sample, sample) for sample in samples]
    results = [f.result() for f in futures]
```

### 批量处理

如果 API 支持批量请求，可以一次发送多个音频。

## 监控和日志

```bash
# 实时查看日志
docker-compose logs -f audio-sandbox

# 查看资源使用
docker stats audio-sandbox
```

## 清理

```bash
# 停止容器
docker-compose down

# 删除数据卷
docker-compose down -v

# 删除镜像
docker rmi audio-processing openclaw-local
```
