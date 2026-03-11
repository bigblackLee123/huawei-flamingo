#!/usr/bin/env python3
"""
SALAMI 数据集下载脚本
使用 mirdata 库下载和验证 SALAMI 数据集
"""

import mirdata
import os
from pathlib import Path

def download_salami(data_home=None):
    """
    下载 SALAMI 数据集
    
    Args:
        data_home: 数据保存路径，默认为 ./datasets/salami
    """
    if data_home is None:
        data_home = os.path.join(os.path.dirname(__file__), 'datasets', 'salami')
    
    # 创建目录
    Path(data_home).mkdir(parents=True, exist_ok=True)
    
    print(f"初始化 SALAMI 数据集...")
    print(f"数据将保存到: {data_home}")
    
    # 初始化数据集
    dataset = mirdata.initialize('salami', data_home=data_home)
    
    # 下载数据集
    print("\n开始下载 SALAMI 数据集...")
    dataset.download()
    
    # 验证数据集
    print("\n验证数据集完整性...")
    missing_files, invalid_checksums = dataset.validate()
    
    if not missing_files and not invalid_checksums:
        print("✓ 数据集下载完成且验证通过！")
    else:
        if missing_files:
            print(f"⚠ 缺失文件: {len(missing_files)}")
        if invalid_checksums:
            print(f"⚠ 校验和错误: {len(invalid_checksums)}")
    
    # 显示数据集信息
    print(f"\n数据集信息:")
    print(f"- Track 总数: {len(dataset.track_ids)}")
    
    # 加载一个示例 track
    if dataset.track_ids:
        sample_track = dataset.choice_track()
        print(f"\n示例 track:")
        print(sample_track)
    
    return dataset

if __name__ == "__main__":
    dataset = download_salami()
