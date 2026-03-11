#!/usr/bin/env python3
"""
使用魔搭社区 API 搜索和下载数据集（简化版）
"""

from modelscope.hub.api import HubApi
from modelscope.hub.file_download import model_file_download
import os
from pathlib import Path

def search_datasets(keyword='music', limit=20):
    """搜索数据集"""
    
    print(f"\n搜索关键词: {keyword}")
    print("=" * 60)
    
    api = HubApi()
    
    try:
        # 搜索数据集 - 使用正确的参数
        results = api.list_datasets()
        
        # 手动过滤包含关键词的数据集
        if keyword:
            filtered = []
            for ds in results:
                name = ds.get('Name', '').lower()
                desc = ds.get('Description', '').lower()
                if keyword.lower() in name or keyword.lower() in desc:
                    filtered.append(ds)
            results = filtered
        
        if not results:
            print("未找到相关数据集")
            return []
        
        print(f"找到 {len(results)} 个数据集\n")
        
        datasets = []
        for i, ds in enumerate(results[:limit], 1):
            name = ds.get('Name', 'N/A')
            desc = ds.get('Description', 'N/A')
            dataset_id = ds.get('Id', 'N/A')
            
            print(f"{i}. {name}")
            print(f"   ID: {dataset_id}")
            if desc and desc != 'N/A':
                print(f"   描述: {desc[:100]}...")
            print()
            
            datasets.append({
                'name': name,
                'id': dataset_id,
                'description': desc
            })
        
        return datasets
        
    except Exception as e:
        print(f"搜索出错: {e}")
        return []

def list_chinese_music_datasets():
    """列出一些中文音乐数据集"""
    
    print("\n" + "=" * 60)
    print("推荐的中文音乐数据集")
    print("=" * 60)
    
    datasets = [
        {
            'name': 'AISHELL-3',
            'description': '中文多说话人语音数据集',
            'keywords': 'speech, chinese, tts'
        },
        {
            'name': 'CN-Celeb',
            'description': '中文名人语音数据集',
            'keywords': 'speech, chinese, speaker'
        },
        {
            'name': 'MusicCaps',
            'description': '音乐描述数据集',
            'keywords': 'music, caption'
        },
    ]
    
    for i, ds in enumerate(datasets, 1):
        print(f"\n{i}. {ds['name']}")
        print(f"   描述: {ds['description']}")
        print(f"   关键词: {ds['keywords']}")
    
    print("\n" + "=" * 60)
    print("提示: 使用 --search 参数搜索更多数据集")
    print("=" * 60)

def download_model_files(model_id, output_dir=None):
    """
    下载模型或数据集文件
    
    Args:
        model_id: 模型/数据集 ID
        output_dir: 输出目录
    """
    if output_dir is None:
        output_dir = os.path.join(os.path.dirname(__file__), 'datasets', 'modelscope')
    
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    
    print(f"\n下载: {model_id}")
    print(f"保存到: {output_dir}")
    
    try:
        # 使用 snapshot_download 下载整个仓库
        from modelscope.hub.snapshot_download import snapshot_download
        
        cache_dir = snapshot_download(
            model_id,
            cache_dir=output_dir
        )
        
        print(f"\n✓ 下载成功!")
        print(f"文件位置: {cache_dir}")
        
        # 列出下载的文件
        if os.path.exists(cache_dir):
            files = os.listdir(cache_dir)
            print(f"\n下载的文件 ({len(files)} 个):")
            for f in files[:10]:  # 只显示前10个
                print(f"  - {f}")
            if len(files) > 10:
                print(f"  ... 还有 {len(files) - 10} 个文件")
        
        return cache_dir
        
    except Exception as e:
        print(f"\n✗ 下载失败: {e}")
        return None

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='魔搭社区数据集工具（简化版）')
    parser.add_argument('--search', type=str, help='搜索关键词')
    parser.add_argument('--list', action='store_true', help='列出推荐数据集')
    parser.add_argument('--download', type=str, help='下载数据集 (提供ID)')
    parser.add_argument('--output', type=str, help='输出目录')
    parser.add_argument('--limit', type=int, default=20, help='搜索结果数量限制')
    
    args = parser.parse_args()
    
    if args.search:
        search_datasets(args.search, args.limit)
    elif args.list:
        list_chinese_music_datasets()
    elif args.download:
        download_model_files(args.download, args.output)
    else:
        print("魔搭社区数据集工具")
        print("\n使用方法:")
        print("  python modelscope_simple.py --search music       # 搜索音乐数据集")
        print("  python modelscope_simple.py --list               # 列出推荐数据集")
        print("  python modelscope_simple.py --download <ID>      # 下载数据集")
        print("\n示例:")
        print("  python modelscope_simple.py --search 中文音乐")
        print("  python modelscope_simple.py --search audio --limit 10")
