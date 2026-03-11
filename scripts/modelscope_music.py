#!/usr/bin/env python3
"""
使用魔搭社区（ModelScope）下载音乐数据集
"""

from modelscope.msdatasets import MsDataset
from modelscope.hub.api import HubApi
import os
from pathlib import Path

def search_music_datasets():
    """搜索魔搭社区的音乐相关数据集"""
    
    print("=" * 60)
    print("搜索魔搭社区的音乐数据集")
    print("=" * 60)
    
    api = HubApi()
    
    # 搜索音乐相关的数据集
    keywords = ['music', 'audio', 'song', 'melody', 'instrument']
    
    for keyword in keywords:
        print(f"\n搜索关键词: {keyword}")
        try:
            datasets = api.list_datasets(keyword=keyword)
            
            if datasets:
                print(f"找到 {len(datasets)} 个数据集:")
                for i, ds in enumerate(datasets[:10], 1):  # 只显示前10个
                    print(f"  {i}. {ds.get('Name', 'N/A')}")
                    print(f"     描述: {ds.get('Description', 'N/A')[:100]}")
                    print(f"     ID: {ds.get('Id', 'N/A')}")
            else:
                print(f"  未找到相关数据集")
        except Exception as e:
            print(f"  搜索出错: {e}")
    
    print("\n" + "=" * 60)

def download_dataset(dataset_id, output_dir=None):
    """
    下载指定的数据集
    
    Args:
        dataset_id: 数据集 ID
        output_dir: 输出目录
    """
    if output_dir is None:
        output_dir = os.path.join(os.path.dirname(__file__), 'datasets', 'modelscope')
    
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    
    print(f"\n下载数据集: {dataset_id}")
    print(f"保存到: {output_dir}")
    
    try:
        # 加载数据集
        dataset = MsDataset.load(
            dataset_id,
            cache_dir=output_dir
        )
        
        print(f"\n✓ 数据集加载成功!")
        
        # 显示数据集信息
        if hasattr(dataset, 'config_kwargs'):
            print(f"配置: {dataset.config_kwargs}")
        
        # 尝试获取数据集大小
        try:
            train_data = dataset['train']
            print(f"训练集大小: {len(train_data)}")
            
            # 显示第一条数据
            if len(train_data) > 0:
                print(f"\n示例数据:")
                print(train_data[0])
        except Exception as e:
            print(f"无法获取数据集详情: {e}")
        
        return dataset
        
    except Exception as e:
        print(f"\n✗ 下载失败: {e}")
        return None

def list_popular_music_datasets():
    """列出一些常用的音乐数据集"""
    
    print("\n" + "=" * 60)
    print("推荐的音乐数据集")
    print("=" * 60)
    
    datasets = [
        {
            'name': 'GTZAN 音乐流派分类',
            'id': 'modelscope/gtzan',
            'description': '1000首音频片段，10个流派'
        },
        {
            'name': 'FMA (Free Music Archive)',
            'id': 'modelscope/fma',
            'description': '免费音乐档案，多种规模可选'
        },
        {
            'name': 'MusicNet',
            'id': 'modelscope/musicnet',
            'description': '古典音乐数据集，带音符标注'
        },
    ]
    
    for i, ds in enumerate(datasets, 1):
        print(f"\n{i}. {ds['name']}")
        print(f"   ID: {ds['id']}")
        print(f"   描述: {ds['description']}")
    
    print("\n" + "=" * 60)
    print("注意: 实际可用的数据集 ID 可能不同，请使用 search_music_datasets() 搜索")
    print("=" * 60)

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='魔搭社区音乐数据集工具')
    parser.add_argument('--search', action='store_true', help='搜索音乐数据集')
    parser.add_argument('--list', action='store_true', help='列出推荐数据集')
    parser.add_argument('--download', type=str, help='下载指定数据集 (提供数据集ID)')
    parser.add_argument('--output', type=str, help='输出目录')
    
    args = parser.parse_args()
    
    if args.search:
        search_music_datasets()
    elif args.list:
        list_popular_music_datasets()
    elif args.download:
        download_dataset(args.download, args.output)
    else:
        print("使用方法:")
        print("  python modelscope_music.py --search          # 搜索音乐数据集")
        print("  python modelscope_music.py --list            # 列出推荐数据集")
        print("  python modelscope_music.py --download <ID>   # 下载数据集")
