# Docker 环境配置说明

## 架构概览

```
┌─────────────────────────────────────────────────────────┐
│                    宿主机 (macOS)                        │
│                                                          │
│  ┌────────────────────────────────────────────────┐    │
│  │         Docker Compose 网络                     │    │
│  │         (music-pipeline)                        │    │
│  │                                                  │    │
│  │  ┌──────────────────┐  ┌──────────────────┐   │    │
│  │  │  openclaw-gateway│  │  audio-sandbox   │   │    │
│  │  │                  │  │                  │   │    │
│  │  │  - Playwright    │  │  - Python 3.11   │   │    │
│  │  │  - Node.js 22    │  │  - librosa       │   │    │
│  │  │  - 浏览器自动化   │  │  - datasets      │   │    │
│  │  │                  │  │  - pandas        │   │    │
│  │  │  Port: 18789     │  │  Port: 5050      │   │    │
│  │  └──────────────────┘  └──────────────────┘   │    │
│  │           │                      │              │    │
│  └───────────┼──────────────────────┼──────────────┘    │
│              │                      │                    │
│              ↓                      ↓                    │
│         shared-data/           datasets/                │
│         results/               scripts/                 │
└─────────────────────────────────────────────────────────┘
```

## 容器说明

### 1. audio-sandbox (音频处理容器)

**用途**: 
- 加载和处理 GTZAN 数据集
- 运行自动化测试脚本
- 计算准确率和生成报告

**技术栈**:
- Python 3.11.14
- librosa (音频处理)
- datasets (Hugging Face)
- pandas (数据分析)
- tqdm (进度条)

**挂载卷**:
- `./datasets` → `/workspace/datasets` (只读)
- `./results` → `/workspace/results` (读写)
- `./scripts` → `/workspace/scripts` (读写)
- `.` → `/workspace/project` (项目代码)

### 2. openclaw-gateway (浏览器自动化容器)

**用途**:
- 使用 Playwright 自动化浏览器
- 访问 musicflamingo.org
- 上传音频并获取结果

**技术栈**:
- Node.js 22.22.0
- Playwright (浏览器自动化)
- Chromium 浏览器

**挂载卷**:
- `./shared-data` → `/home/node/data` (共享数据)

## 数据流

```
1. 数据准备
   datasets/gtzan/ (宿主机)
   ↓
   /workspace/datasets/gtzan/ (audio-sandbox 容器)

2. 音频处理
   audio-sandbox 读取音频文件
   ↓
   复制到 shared-data/
   ↓
   openclaw-gateway 访问

3. 自动化测试
   openclaw-gateway 上传音频到 musicflamingo.org
   ↓
   获取识别结果
   ↓
   返回给 audio-sandbox

4. 结果保存
   audio-sandbox 计算准确率
   ↓
   保存到 results/ (宿主机可访问)
```

## 环境变量配置

### MiniMax API 配置

创建 `.env` 文件：

```bash
# MiniMax API
MINIMAX_API_KEY=your_api_key_here
MINIMAX_GROUP_ID=your_group_id_here

# Music Flamingo
MUSIC_FLAMINGO_URL=https://musicflamingo.org/

# 测试配置
MAX_SAMPLES=100
TEST_METHOD=browser  # browser 或 api
```

在 `docker-compose.yml` 中引用：

```yaml
services:
  audio-sandbox:
    env_file:
      - .env
```

## 构建和运行

### 方式 1: 使用脚本（推荐）

```bash
# 运行测试（默认 10 个样本）
./run_test.sh

# 测试 100 个样本
./run_test.sh 100

# 测试全部样本
./run_test.sh 999
```

### 方式 2: 手动操作

```bash
# 1. 构建镜像
docker-compose build

# 2. 启动容器
docker-compose up -d

# 3. 查看日志
docker-compose logs -f audio-sandbox

# 4. 进入容器
docker exec -it audio-sandbox bash

# 5. 运行测试
python /workspace/project/music_flamingo_automation.py --max-samples 10

# 6. 停止容器
docker-compose down
```

## 开发调试

### 进入容器调试

```bash
# 进入音频处理容器
docker exec -it audio-sandbox bash

# 测试 Python 环境
python --version
pip list

# 测试数据集加载
python -c "from datasets import load_from_disk; ds = load_from_disk('/workspace/datasets/gtzan'); print(len(ds['train']))"
```

### 查看容器资源使用

```bash
# 实时监控
docker stats audio-sandbox openclaw-gateway

# 查看容器详情
docker inspect audio-sandbox
```

### 重新构建（清除缓存）

```bash
docker-compose build --no-cache audio-sandbox
```

## 网络配置

两个容器在同一个 Docker 网络 `music-pipeline` 中，可以互相通信：

```bash
# 在 audio-sandbox 中访问 openclaw-gateway
curl http://openclaw-gateway:18789

# 在 openclaw-gateway 中访问 audio-sandbox
curl http://audio-sandbox:5050
```

## 数据持久化

### 卷管理

```bash
# 查看卷
docker volume ls

# 查看 openclaw_home 卷详情
docker volume inspect data_collect_openclaw_home

# 备份卷
docker run --rm -v data_collect_openclaw_home:/data -v $(pwd):/backup alpine tar czf /backup/openclaw_home_backup.tar.gz -C /data .

# 恢复卷
docker run --rm -v data_collect_openclaw_home:/data -v $(pwd):/backup alpine tar xzf /backup/openclaw_home_backup.tar.gz -C /data
```

## 性能优化

### 1. 使用本地缓存

```yaml
volumes:
  - ~/.cache/huggingface:/root/.cache/huggingface:ro
```

### 2. 限制资源使用

```yaml
services:
  audio-sandbox:
    deploy:
      resources:
        limits:
          cpus: '2'
          memory: 4G
```

### 3. 并行处理

修改脚本支持多进程：

```python
from multiprocessing import Pool

with Pool(processes=4) as pool:
    results = pool.map(process_audio, audio_files)
```

## 故障排除

### 问题 1: 容器无法启动

```bash
# 查看详细日志
docker-compose logs audio-sandbox

# 检查端口占用
lsof -i :5050

# 重新创建容器
docker-compose down
docker-compose up -d --force-recreate
```

### 问题 2: 数据集路径错误

```bash
# 检查挂载
docker exec audio-sandbox ls -la /workspace/datasets/gtzan

# 检查权限
docker exec audio-sandbox ls -la /workspace/results
```

### 问题 3: 内存不足

```bash
# 增加 Docker 内存限制（Docker Desktop）
# Settings → Resources → Memory → 8GB

# 或在 docker-compose.yml 中限制单个容器
deploy:
  resources:
    limits:
      memory: 2G
```

## 清理

```bash
# 停止并删除容器
docker-compose down

# 删除卷
docker-compose down -v

# 删除镜像
docker rmi audio-processing openclaw-local

# 清理所有未使用的资源
docker system prune -a
```

## 下一步

1. ✅ Docker 环境已配置
2. ⏳ 实现浏览器自动化逻辑
3. ⏳ 集成 MiniMax API
4. ⏳ 优化并行处理
5. ⏳ 添加监控和日志
