#!/usr/bin/env python3
"""
下载 GTZAN 音乐流派分类数据集
"""

import os
from pathlib import Path

def download_gtzan_huggingface():
    """使用 Hugging Face datasets 库下载 GTZAN"""
    try:
        from datasets import load_dataset
        
        print("正在从 Hugging Face 下载 GTZAN 数据集...")
        print("=" * 60)
        
        # 下载数据集 - 使用新的数据集源
        dataset = load_dataset("sanchit-gandhi/gtzan")
        
        print(f"\n✓ 下载成功!")
        print(f"训练集大小: {len(dataset['train'])} 个样本")
        
        # 保存到本地
        output_dir = os.path.join(os.path.dirname(__file__), 'datasets', 'gtzan')
        Path(output_dir).mkdir(parents=True, exist_ok=True)
        
        dataset.save_to_disk(output_dir)
        print(f"数据集已保存到: {output_dir}")
        
        # 显示数据集信息
        print("\n数据集信息:")
        print(f"  特征: {dataset['train'].features}")
        
        # 统计流派分布
        if 'train' in dataset:
            genres = {}
            for item in dataset['train']:
                genre = item.get('genre', 'unknown')
                genres[genre] = genres.get(genre, 0) + 1
            
            print(f"\n流派分布:")
            for genre, count in sorted(genres.items()):
                print(f"  {genre}: {count} 首")
        
        return dataset
        
    except ImportError:
        print("错误: 需要安装 datasets 库")
        print("运行: pip install datasets")
        return None
    except Exception as e:
        print(f"下载失败: {e}")
        import traceback
        traceback.print_exc()
        return None

def download_gtzan_modelscope():
    """使用魔搭社区下载 GTZAN"""
    try:
        from modelscope.hub.snapshot_download import snapshot_download
        
        print("正在从魔搭社区下载 GTZAN 数据集...")
        print("=" * 60)
        
        output_dir = os.path.join(os.path.dirname(__file__), 'datasets', 'modelscope')
        Path(output_dir).mkdir(parents=True, exist_ok=True)
        
        # 下载数据集
        cache_dir = snapshot_download(
            'ccmusic-database/gtzan',
            cache_dir=output_dir
        )
        
        print(f"\n✓ 下载成功!")
        print(f"文件位置: {cache_dir}")
        
        return cache_dir
        
    except ImportError:
        print("错误: 需要安装 modelscope 库")
        print("运行: pip install modelscope")
        return None
    except Exception as e:
        print(f"下载失败: {e}")
        return None

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='下载 GTZAN 数据集')
    parser.add_argument('--source', type=str, choices=['huggingface', 'modelscope'], 
                        default='huggingface', help='数据源 (默认: huggingface)')
    
    args = parser.parse_args()
    
    print("GTZAN 音乐流派分类数据集下载工具")
    print("=" * 60)
    print("数据集包含 1000 首音频，10 个流派:")
    print("  blues, classical, country, disco, hiphop,")
    print("  jazz, metal, pop, reggae, rock")
    print("=" * 60)
    
    if args.source == 'huggingface':
        download_gtzan_huggingface()
    else:
        download_gtzan_modelscope()
