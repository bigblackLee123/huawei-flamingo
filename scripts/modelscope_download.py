#!/usr/bin/env python3
"""
从魔搭社区下载音乐/音频数据集
"""

import os
from pathlib import Path

def download_dataset(dataset_id, output_dir=None):
    """
    从魔搭社区下载数据集
    
    Args:
        dataset_id: 数据集 ID (格式: owner/dataset_name)
        output_dir: 输出目录
    """
    if output_dir is None:
        output_dir = os.path.join(os.path.dirname(__file__), 'datasets', 'modelscope')
    
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    
    print(f"\n下载数据集: {dataset_id}")
    print(f"保存到: {output_dir}")
    print("=" * 60)
    
    try:
        from modelscope.hub.snapshot_download import snapshot_download
        
        cache_dir = snapshot_download(
            dataset_id,
            cache_dir=output_dir
        )
        
        print(f"\n✓ 下载成功!")
        print(f"文件位置: {cache_dir}")
        
        # 列出下载的文件
        if os.path.exists(cache_dir):
            import glob
            files = glob.glob(os.path.join(cache_dir, '**/*'), recursive=True)
            files = [f for f in files if os.path.isfile(f)]
            
            print(f"\n下载的文件 ({len(files)} 个):")
            for f in files[:15]:  # 只显示前15个
                rel_path = os.path.relpath(f, cache_dir)
                size = os.path.getsize(f) / (1024 * 1024)  # MB
                print(f"  - {rel_path} ({size:.2f} MB)")
            if len(files) > 15:
                print(f"  ... 还有 {len(files) - 15} 个文件")
        
        return cache_dir
        
    except Exception as e:
        print(f"\n✗ 下载失败: {e}")
        print("\n可能的原因:")
        print("  1. 数据集 ID 不正确")
        print("  2. 需要登录或权限")
        print("  3. 网络连接问题")
        return None

def list_recommended_datasets():
    """列出推荐的音乐/音频数据集"""
    
    print("\n" + "=" * 60)
    print("魔搭社区推荐的音乐/音频数据集")
    print("=" * 60)
    
    datasets = [
        {
            'id': 'modelscope/speech_asr_aishell-1_trainsets',
            'name': 'AISHELL-1',
            'description': '中文语音识别数据集，178小时',
            'type': '语音'
        },
        {
            'id': 'modelscope/speech_tts_datasets',
            'name': 'TTS 数据集',
            'description': '文本转语音数据集',
            'type': '语音'
        },
        {
            'id': 'modelscope/Youku-mPLUG',
            'name': 'Youku-mPLUG',
            'description': '视频理解数据集（包含音频）',
            'type': '多模态'
        },
    ]
    
    print("\n推荐数据集:")
    for i, ds in enumerate(datasets, 1):
        print(f"\n{i}. {ds['name']} ({ds['type']})")
        print(f"   ID: {ds['id']}")
        print(f"   描述: {ds['description']}")
    
    print("\n" + "=" * 60)
    print("使用方法:")
    print("  python modelscope_download.py <dataset_id>")
    print("\n示例:")
    print("  python modelscope_download.py modelscope/speech_asr_aishell-1_trainsets")
    print("=" * 60)

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        list_recommended_datasets()
    else:
        dataset_id = sys.argv[1]
        output_dir = sys.argv[2] if len(sys.argv) > 2 else None
        download_dataset(dataset_id, output_dir)
