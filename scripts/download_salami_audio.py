#!/usr/bin/env python3
"""
下载 SALAMI 数据集的音频文件（从 YouTube）
使用 yt-dlp 下载前 N 首歌曲
"""

import os
import pandas as pd
import subprocess
from pathlib import Path

def download_salami_audio(num_songs=100, data_home=None):
    """
    从 YouTube 下载 SALAMI 音频
    
    Args:
        num_songs: 要下载的歌曲数量，默认 100
        data_home: 数据保存路径
    """
    if data_home is None:
        data_home = os.path.join(os.path.dirname(__file__), 'datasets', 'salami_audio')
    
    # 创建目录
    Path(data_home).mkdir(parents=True, exist_ok=True)
    
    # 读取 YouTube 配对列表
    pairings_file = os.path.join(
        os.path.dirname(__file__), 
        'datasets', 
        'matching-salami', 
        'salami_youtube_pairings.csv'
    )
    
    if not os.path.exists(pairings_file):
        print(f"错误: 找不到配对文件 {pairings_file}")
        print("请先运行: git clone https://github.com/jblsmith/matching-salami.git datasets/matching-salami")
        return
    
    # 读取配对数据
    df = pd.read_csv(pairings_file)
    print(f"找到 {len(df)} 个 YouTube 配对")
    
    # 只下载前 N 首
    df_subset = df.head(num_songs)
    print(f"\n准备下载前 {len(df_subset)} 首歌曲")
    
    # 检查 yt-dlp 是否安装
    try:
        subprocess.run(['yt-dlp', '--version'], capture_output=True, check=True)
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("\n错误: 未安装 yt-dlp")
        print("请安装: pip install yt-dlp")
        print("或使用 brew: brew install yt-dlp")
        return
    
    # 下载音频
    success_count = 0
    failed_ids = []
    
    for idx, row in df_subset.iterrows():
        salami_id = row['salami_id']
        youtube_id = row['youtube_id']
        
        output_file = os.path.join(data_home, f"{salami_id}.mp3")
        
        # 跳过已下载的文件
        if os.path.exists(output_file):
            print(f"[{idx+1}/{len(df_subset)}] 跳过 SALAMI ID {salami_id} (已存在)")
            success_count += 1
            continue
        
        print(f"\n[{idx+1}/{len(df_subset)}] 下载 SALAMI ID {salami_id} (YouTube: {youtube_id})")
        
        try:
            # 使用 yt-dlp 下载音频
            cmd = [
                'yt-dlp',
                '-x',  # 只下载音频
                '--audio-format', 'mp3',  # 转换为 mp3
                '--audio-quality', '0',  # 最佳质量
                '-o', output_file,  # 输出文件名
                f'https://www.youtube.com/watch?v={youtube_id}'
            ]
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=300  # 5分钟超时
            )
            
            if result.returncode == 0 and os.path.exists(output_file):
                print(f"  ✓ 成功")
                success_count += 1
            else:
                print(f"  ✗ 失败")
                failed_ids.append(salami_id)
                
        except subprocess.TimeoutExpired:
            print(f"  ✗ 超时")
            failed_ids.append(salami_id)
        except Exception as e:
            print(f"  ✗ 错误: {e}")
            failed_ids.append(salami_id)
    
    # 总结
    print("\n" + "="*60)
    print(f"下载完成!")
    print(f"成功: {success_count}/{len(df_subset)}")
    if failed_ids:
        print(f"失败的 ID: {failed_ids}")
    print(f"音频保存在: {data_home}")
    print("="*60)

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='下载 SALAMI 音频')
    parser.add_argument('-n', '--num', type=int, default=100, 
                       help='要下载的歌曲数量 (默认: 100)')
    parser.add_argument('-o', '--output', type=str, default=None,
                       help='输出目录 (默认: ./datasets/salami_audio)')
    
    args = parser.parse_args()
    
    download_salami_audio(num_songs=args.num, data_home=args.output)
