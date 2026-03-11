#!/usr/bin/env python3
"""
下载 Ballroom 数据集（音频 + 节拍标注）
"""

import os
import subprocess
from pathlib import Path
import requests
from tqdm import tqdm

def download_file(url, output_path):
    """下载文件并显示进度"""
    response = requests.get(url, stream=True)
    total_size = int(response.headers.get('content-length', 0))
    
    with open(output_path, 'wb') as f, tqdm(
        desc=output_path.name,
        total=total_size,
        unit='B',
        unit_scale=True,
        unit_divisor=1024,
    ) as pbar:
        for chunk in response.iter_content(chunk_size=8192):
            f.write(chunk)
            pbar.update(len(chunk))

def verify_file_md5(file_path, expected_md5):
    """验证文件MD5"""
    import hashlib
    md5_hash = hashlib.md5()
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            md5_hash.update(chunk)
    return md5_hash.hexdigest() == expected_md5

def download_ballroom_audio(data_home=None, num_files=50):
    """
    下载 Ballroom 音频文件
    
    Args:
        data_home: 保存路径
        num_files: 要提取的文件数量（默认50）
    """
    if data_home is None:
        data_home = os.path.join(os.path.dirname(__file__), 'datasets', 'ballroom')
    
    Path(data_home).mkdir(parents=True, exist_ok=True)
    
    audio_url = "http://mtg.upf.edu/ismir2004/contest/tempoContest/data1.tar.gz"
    tar_file = os.path.join(data_home, "data1.tar.gz")
    expected_md5 = "2872a3e52070bc342a4510a95e2fa0b8"
    
    print("Ballroom 数据集下载")
    print("=" * 60)
    print("数据集信息:")
    print(f"  - 下载数量: {num_files} 个音频文件")
    print("  - 8 种舞蹈风格: ChaChaCha, Jive, Quickstep, Rumba,")
    print("                  Samba, Tango, VienneseWaltz, Waltz")
    print("=" * 60)
    
    # 检查文件是否存在且完整
    need_download = True
    if os.path.exists(tar_file):
        print(f"\n检查已存在的文件: {tar_file}")
        print("正在验证文件完整性（MD5）...")
        if verify_file_md5(tar_file, expected_md5):
            print("✓ 文件完整")
            need_download = False
        else:
            print("✗ 文件不完整或已损坏，将重新下载")
            os.remove(tar_file)
    
    # 下载音频
    if need_download:
        print(f"\n正在下载音频文件...")
        try:
            download_file(audio_url, Path(tar_file))
            print(f"✓ 下载完成: {tar_file}")
            
            # 验证下载的文件
            print("正在验证下载文件...")
            if not verify_file_md5(tar_file, expected_md5):
                print("✗ 下载的文件MD5不匹配，请重试")
                return
            print("✓ 文件验证通过")
        except Exception as e:
            print(f"✗ 下载失败: {e}")
            return
    
    # 解压（只提取指定数量的文件）
    print(f"\n正在解压前 {num_files} 个文件...")
    try:
        import tarfile
        extracted_count = 0
        
        with tarfile.open(tar_file, 'r:gz') as tar:
            members = [m for m in tar.getmembers() if m.name.endswith('.wav')]
            
            for member in members[:num_files]:
                # 提取到 data_home 目录，保持原始目录结构
                tar.extract(member, data_home)
                extracted_count += 1
                if extracted_count % 10 == 0:
                    print(f"  已提取 {extracted_count}/{num_files} 个文件")
        
        print(f"✓ 解压完成: {extracted_count} 个文件")
    except Exception as e:
        print(f"✗ 解压失败: {e}")
        print(f"\n提示: 文件可能已损坏，请删除后重新下载:")
        print(f"  rm {tar_file}")
        print(f"  python download_ballroom.py -n {num_files}")
        return
    
    print(f"\n音频文件保存在: {data_home}")

def download_ballroom_annotations(data_home=None):
    """
    下载 Ballroom 节拍和小节标注
    """
    if data_home is None:
        data_home = os.path.join(os.path.dirname(__file__), 'datasets', 'ballroom')
    
    annotations_dir = os.path.join(data_home, 'BallroomAnnotations')
    
    print("\n正在下载节拍标注...")
    print("=" * 60)
    
    if os.path.exists(annotations_dir):
        print(f"标注已存在: {annotations_dir}")
        print("如需更新，请先删除该目录")
        return
    
    # 克隆标注仓库
    try:
        subprocess.run([
            'git', 'clone',
            'https://github.com/CPJKU/BallroomAnnotations.git',
            annotations_dir
        ], check=True)
        print(f"✓ 标注下载完成: {annotations_dir}")
    except Exception as e:
        print(f"✗ 下载失败: {e}")
        return
    
    print("\n标注格式:")
    print("  每行: <时间(秒)> <节拍ID>")
    print("  节拍ID=1 表示下拍(downbeat)")
    print("  示例: 9.430022675  3  (第3拍在9.43秒)")

def show_dataset_info(data_home=None):
    """显示数据集信息"""
    if data_home is None:
        data_home = os.path.join(os.path.dirname(__file__), 'datasets', 'ballroom')
    
    print("\n" + "=" * 60)
    print("Ballroom 数据集信息")
    print("=" * 60)
    
    # 统计音频文件
    audio_dir = os.path.join(data_home, 'BallroomData')
    if os.path.exists(audio_dir):
        styles = [d for d in os.listdir(audio_dir) if os.path.isdir(os.path.join(audio_dir, d))]
        print(f"\n音频文件:")
        total_audio = 0
        for style in sorted(styles):
            style_dir = os.path.join(audio_dir, style)
            count = len([f for f in os.listdir(style_dir) if f.endswith('.wav')])
            print(f"  {style}: {count} 首")
            total_audio += count
        print(f"  总计: {total_audio} 首")
    
    # 统计标注文件
    annotations_dir = os.path.join(data_home, 'BallroomAnnotations', 'ballroomData')
    if os.path.exists(annotations_dir):
        styles = [d for d in os.listdir(annotations_dir) if os.path.isdir(os.path.join(annotations_dir, d))]
        print(f"\n节拍标注:")
        total_beats = 0
        for style in sorted(styles):
            style_dir = os.path.join(annotations_dir, style)
            count = len([f for f in os.listdir(style_dir) if f.endswith('.beats')])
            print(f"  {style}: {count} 个")
            total_beats += count
        print(f"  总计: {total_beats} 个")
    
    print("\n数据集位置: " + data_home)
    print("=" * 60)

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='下载 Ballroom 数据集')
    parser.add_argument('--audio-only', action='store_true', help='只下载音频')
    parser.add_argument('--annotations-only', action='store_true', help='只下载标注')
    parser.add_argument('--info', action='store_true', help='显示数据集信息')
    parser.add_argument('-n', '--num', type=int, default=50, help='下载的音频文件数量（默认50）')
    parser.add_argument('-o', '--output', type=str, default=None, help='输出目录')
    
    args = parser.parse_args()
    
    if args.info:
        show_dataset_info(args.output)
    elif args.audio_only:
        download_ballroom_audio(args.output, args.num)
    elif args.annotations_only:
        download_ballroom_annotations(args.output)
    else:
        # 下载全部
        download_ballroom_audio(args.output, args.num)
        download_ballroom_annotations(args.output)
        show_dataset_info(args.output)
