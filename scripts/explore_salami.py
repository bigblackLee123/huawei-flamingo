#!/usr/bin/env python3
"""
探索 SALAMI 数据集
"""

import os
import pandas as pd
from pathlib import Path

def explore_salami(data_home=None):
    """探索 SALAMI 数据集内容"""
    
    if data_home is None:
        data_home = os.path.join(os.path.dirname(__file__), 'datasets', 'salami')
    
    print("=" * 60)
    print("SALAMI 数据集概览")
    print("=" * 60)
    
    # 检查标注目录
    annotations_dir = os.path.join(data_home, "annotations")
    if os.path.exists(annotations_dir):
        song_ids = [d for d in os.listdir(annotations_dir) 
                   if os.path.isdir(os.path.join(annotations_dir, d))]
        print(f"\n✓ 标注文件数量: {len(song_ids)} 首歌曲")
        print(f"  路径: {annotations_dir}")
    
    # 读取元数据
    metadata_file = os.path.join(data_home, "metadata", "metadata.csv")
    if os.path.exists(metadata_file):
        df = pd.read_csv(metadata_file)
        print(f"\n✓ 元数据文件: {metadata_file}")
        print(f"  记录数: {len(df)}")
        print(f"  字段: {', '.join(df.columns.tolist())}")
        
        # 显示前几条记录
        print(f"\n前 5 条记录:")
        print(df.head().to_string())
        
        # 统计信息
        if 'source' in df.columns:
            print(f"\n数据来源分布:")
            print(df['source'].value_counts())
    
    # 查看一个示例标注文件
    if song_ids:
        sample_id = song_ids[0]
        sample_dir = os.path.join(annotations_dir, sample_id)
        annotation_files = [f for f in os.listdir(sample_dir) if f.endswith('.txt')]
        
        print(f"\n示例标注 (ID: {sample_id}):")
        print(f"  标注文件数: {len(annotation_files)}")
        
        if annotation_files:
            sample_file = os.path.join(sample_dir, annotation_files[0])
            print(f"\n  文件内容预览 ({annotation_files[0]}):")
            with open(sample_file, 'r', encoding='utf-8', errors='ignore') as f:
                lines = f.readlines()[:10]
                for line in lines:
                    print(f"    {line.rstrip()}")
    
    print("\n" + "=" * 60)
    print("注意: SALAMI 只包含结构标注，不包含音频文件")
    print("音频匹配信息: https://github.com/jblsmith/matching-salami")
    print("=" * 60)

if __name__ == "__main__":
    explore_salami()
