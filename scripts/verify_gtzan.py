#!/usr/bin/env python3
"""
验证 GTZAN 数据集
"""

import os
from pathlib import Path

def verify_gtzan():
    """验证已下载的 GTZAN 数据集"""
    from datasets import load_from_disk
    
    dataset_path = os.path.join(os.path.dirname(__file__), 'datasets', 'gtzan')
    
    if not os.path.exists(dataset_path):
        print(f"❌ 数据集不存在: {dataset_path}")
        print("请先运行: python download_gtzan.py")
        return
    
    print("正在加载 GTZAN 数据集...")
    print("=" * 60)
    
    dataset = load_from_disk(dataset_path)
    
    print(f"✓ 数据集加载成功!")
    print(f"\n数据集大小: {len(dataset['train'])} 个样本")
    print(f"特征: {list(dataset['train'].features.keys())}")
    
    # 统计流派分布（不解码音频）
    genres = {}
    genre_feature = dataset['train'].features['genre']
    
    # 使用 with_format 避免解码音频
    dataset_no_audio = dataset['train'].with_format('python', columns=['genre', 'file'])
    
    for item in dataset_no_audio:
        genre_id = item['genre']
        genre_name = genre_feature.names[genre_id]
        genres[genre_name] = genres.get(genre_name, 0) + 1
    
    print(f"\n流派分布:")
    print("-" * 40)
    for genre, count in sorted(genres.items()):
        print(f"  {genre:12s}: {count:3d} 首")
    
    print(f"\n总计: {sum(genres.values())} 首")
    
    # 显示第一个样本信息（不解码音频）
    print("\n" + "=" * 60)
    print("第一个样本:")
    print("-" * 40)
    first_sample = dataset_no_audio[0]
    genre_name = genre_feature.names[first_sample['genre']]
    print(f"  文件: {first_sample['file']}")
    print(f"  流派: {genre_name}")
    
    # 显示音频特征信息
    audio_feature = dataset['train'].features['audio']
    print(f"  音频采样率: {audio_feature.sampling_rate} Hz")
    print(f"  音频格式: WAV")
    
    print("\n✓ 数据集验证完成!")
    print("\n提示: 如需解码音频数据，请安装: pip install torchaudio")

if __name__ == "__main__":
    try:
        verify_gtzan()
    except ImportError:
        print("错误: 需要安装 datasets 库")
        print("运行: pip install datasets")
    except Exception as e:
        print(f"验证失败: {e}")
        import traceback
        traceback.print_exc()
