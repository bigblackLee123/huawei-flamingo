#!/bin/bash
# Music Flamingo 自动化测试启动脚本

set -e

echo "=========================================="
echo "Music Flamingo 自动化测试"
echo "=========================================="

# 检查 Docker 是否运行
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker 未运行，请先启动 Docker"
    exit 1
fi

# 检查数据集是否存在
if [ ! -d "datasets/gtzan" ]; then
    echo "❌ GTZAN 数据集不存在"
    echo "请先运行: python download_gtzan.py"
    exit 1
fi

# 构建镜像
echo ""
echo "📦 构建 Docker 镜像..."
docker-compose build audio-sandbox

# 启动容器
echo ""
echo "🚀 启动容器..."
docker-compose up -d audio-sandbox

# 等待容器就绪
echo ""
echo "⏳ 等待容器就绪..."
sleep 3

# 检查容器状态
if ! docker-compose ps | grep -q "audio-sandbox.*Up"; then
    echo "❌ 容器启动失败"
    docker-compose logs audio-sandbox
    exit 1
fi

echo "✓ 容器已就绪"

# 运行测试
echo ""
echo "🧪 开始测试..."
echo ""

# 默认测试 10 个样本
MAX_SAMPLES=${1:-10}

docker exec audio-sandbox python /workspace/project/music_flamingo_automation.py \
    --dataset /workspace/datasets/gtzan \
    --output /workspace/results \
    --max-samples $MAX_SAMPLES

echo ""
echo "=========================================="
echo "✓ 测试完成！"
echo "结果保存在: results/ 目录"
echo "=========================================="
